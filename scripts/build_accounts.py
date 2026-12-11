"""Build the Target Accounts table from the saved evidence.

Inputs (all in data/):
  fit_check.csv       SOC 2 Type II statement, trust platform, bank wording   (scripts/fit_check.py)
  size_hq.csv         HQ and employee count from a ZoomInfo company search   (no credits, raw JSON kept privately)
  job_signals.csv     open jobs naming security review work                  (scripts/job_signals.py)
  size_linkedin.csv   LinkedIn company page, size band and employee count (Clay search, no credits), second size source
  news_signals.csv    dated bank or credit union announcements, each link opened and its date read on the page
  manual_review.csv   decisions a script cannot make (agency, ownership, customer type) and one product note per company

Outputs:
  data/funnel.csv                every candidate, kept or dropped, with the rule that decided it
  output/Target_Accounts.csv     the 14 template columns, sorted by score
  output/Target_Accounts.xlsx    same rows, laid out like Maildoso's template

Scoring (Part 1):
  +3  open job post naming security questionnaires or security reviews
  +2  product holds bank customer data or moves money (regulators expect deeper reviews)
  +1  new or expanded bank or credit union relationship announced in the last 12 months
  +1  no self-serve trust center found (documents are likely shared by hand)
  -2  trust center on a platform that sells questionnaire answering (Vanta, Drata/SafeBase, Secureframe)
  A = 5 or more, B = 3 or 4, C = 2 or less
"""
import csv, glob, html, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
D = lambda *p: os.path.join(ROOT, *p)
def evidence_date():
    """Verification date = the UTC date the fit check read the pages (from data/fit_check.csv)."""
    rows = list(csv.DictReader(open(D("data", "fit_check.csv"))))
    return min(r["checked_at_utc"][:10] for r in rows) if rows else str(date.today())
MIN_EMP, MAX_EMP = 50, 500
SIZE_DATA_DATE = "2026-12-10"  # the day the ZoomInfo and LinkedIn searches in data/size_*.csv were run
SCRIPT_RENDERED_PLATFORMS = {"Vanta", "SafeBase (Drata)", "Drata", "Secureframe"}
SOC2 = re.compile(r"SOC\s*(?:2|II)\s*(?:®)?[\s,:\-]*Type\s*(?:II|2)\b|SOC\s*(?:2|II)[^.]{0,30}Type\s*(?:I|1)\s*(?:and|&|/)\s*(?:Type\s*)?(?:II|2)\b", re.I)
SELF = re.compile(r"\b(maintain|achiev|receiv|certifi|audit|complian|adhere|attest|we |our )", re.I)


def read(name):
    return {r["domain"]: r for r in csv.DictReader(open(D("data", name)))}


def page_text(url):
    """Visible text of a saved page, found by URL in data/pages/."""
    for meta in glob.glob(D("data", "pages", "*", "*.json")):
        m = json.load(open(meta))
        if m["final_url"].rstrip("/") == url.rstrip("/") or m["url"].rstrip("/") == url.rstrip("/"):
            body = open(meta[:-5] + ".html", encoding="utf-8", errors="ignore").read()
            body = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", body)
            return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", body)))
    return ""


def tidy(quote):
    quote = re.sub(r"[\u200b-\u200d\ufeff]", "", quote).strip()
    if not quote.endswith((".", "...")):
        quote = quote[:quote.rfind(" ")].rstrip(",;:") + "..." if " " in quote else quote
    return quote


def best_quote(url, fallback, override=""):
    """The sentence where the company states SOC 2 Type II, preferring one written in its own voice.
    A hand-picked override is used only if that exact text is on the saved page."""
    text = re.sub(r"[\u200b-\u200d\ufeff]", "", page_text(url) or fallback)
    if override:
        if override not in text:
            # the page changed since it was checked by hand: keep the row, flag it, never invent a quote
            print(f"WARNING quote not found on current copy of {url}: re-verify")
            return "[RE-VERIFY: this quote was not found on the latest copy of the page] " + override
        return override if override.endswith(".") else override + "..."
    return tidy(_pick(text, fallback))


def _pick(text, fallback):
    best = None
    for m in SOC2.finditer(text):
        start = max(text.rfind(". ", 0, m.start()), m.start() - 170) + 1
        end = text.find(". ", m.end())
        end = min(end + 1 if end != -1 else len(text), m.end() + 170)
        quote = text[start:end].strip()
        if SELF.search(quote) and len(quote) > 40 and not re.search(r"Skip to content", quote):
            return quote
        best = best or quote
    return best or fallback[:300]


def bank_evidence(domain, f):
    for host in (domain, "www." + domain):
        for meta in glob.glob(D("data", "pages", host, "*.json")):
            m = json.load(open(meta))
            if m["url"].rstrip("/") in (f"https://{domain}", f"https://www.{domain}") and m["status"] == 200:
                raw = open(meta[:-5] + ".html", encoding="utf-8", errors="ignore").read()
                title = re.search(r"(?is)<title[^>]*>(.*?)</title>", raw)
                title = re.sub(r"\s+", " ", html.unescape(title.group(1))).strip() if title else ""
                if re.search(r"bank|credit union", title, re.I):
                    return f"Homepage title: \"{title}\""
    terms = sorted({t.lower() for t in re.findall(r"credit unions?|community banks?|financial institutions?|banks", f["bank_excerpt"] + " ", re.I)})
    if int(f["bank_terms_on_homepage"] or 0):
        return f"Homepage mentions bank or credit union terms {f['bank_terms_on_homepage']} times (e.g. {', '.join(terms[:3]) or 'banks'})"
    return ""


def main():
    cands = list(csv.DictReader(open(D("data", "candidates.csv"))))
    fit, size, jobs, news, review = (read("fit_check.csv"), read("size_hq.csv"), read("job_signals.csv"),
                                     read("news_signals.csv"), read("manual_review.csv"))
    li = read("size_linkedin.csv")
    TODAY = evidence_date()
    funnel, accounts = [], []
    for c in cands:
        d = c["domain"]
        f, s, rv = fit[d], size[d], review.get(d, {})
        emp = int(s["employees_zi"]) if s["employees_zi"].isdigit() else None
        decision, reason = "keep", ""
        has_statement = f["soc2_type2"] in ("yes", "yes (page data)") or rv.get("decision") == "include"
        if not has_statement:
            why = f["fit_reason"]
            if rv.get("decision") == "exclude" and rv["reason"] not in why:
                why += "; hand review: " + rv["reason"]
            decision, reason = "drop", "step 1, SOC 2 Type II statement: " + why
        elif emp is None or not (MIN_EMP <= emp <= MAX_EMP):
            decision, reason = "drop", f"step 2, size: {emp} employees (ZoomInfo), outside {MIN_EMP} to {MAX_EMP}"
        elif s["hq_country"] != "United States":
            decision, reason = "drop", f"step 3, HQ not in the US (ZoomInfo: '{s['hq_country'] or 'no HQ on record'}')"
        elif rv.get("decision") == "exclude":
            decision, reason = "drop", "step 4, segment rules: " + rv["reason"]
        elif f["fit_status"] != "PASS" and rv.get("decision") != "include":
            decision, reason = "drop", "step 4, segment rules: " + f["fit_reason"]
        funnel.append({"company": c["company"], "domain": d, "decision": decision, "reason": reason or "passes every rule",
                       "soc2_type2": f["soc2_type2"], "employees_zoominfo": s["employees_zi"],
                       "hq": ", ".join(x for x in (s["hq_city"], s["hq_state"], s["hq_country"]) if x),
                       "trust_platform": f["trust_platform"]})
        if decision != "keep":
            continue

        j, n = jobs.get(d, {}), news.get(d, {})
        tc_note = rv.get("trust_center_note", "")
        has_trust_center = tc_note.startswith("yes") or bool(f["trust_platform"]) or any(
            json.load(open(m))["status"] == 200 for h in ("trust." + d, "security." + d)
            for m in glob.glob(D("data", "pages", h, "*.json")))
        trust_unknown = tc_note.startswith("unknown")
        parts, score = [], 0
        if j.get("signal") == "yes":
            score += 3; parts.append(f"+3 open job ({j['job_title']}, {j['job_date']}) names security review work")
        score += 2; parts.append("+2 " + rv.get("product_note", "holds customer data"))
        if n:
            score += 1; parts.append(f"+1 {n['announcement']} ({n['date']})")
        if not has_trust_center and not trust_unknown:
            score += 1; parts.append("+1 no self-serve trust center found")
        if f["trust_platform"] in SCRIPT_RENDERED_PLATFORMS:
            score -= 2; parts.append(f"-2 trust center on {f['trust_platform']}, which sells questionnaire answering")
        tier = "A" if score >= 5 else "B" if score >= 3 else "C"

        if j.get("signal") == "yes":
            ex = j["job_excerpt"]
            ex = ex[ex.find(" ", 40) + 1: ex.rfind(" ", 0, 290)].lstrip("-. ")
            signal = f"Open job, {j['job_title']} (posted or updated {j['job_date']}): \"...{ex}...\""
            signal_url = re.sub(r"(&gh_jid=\d+)+$", "", j["job_url"])
        elif n:
            signal, signal_url = f"{n['announcement']} ({n['date']})", n["url"]
        elif tc_note.startswith("yes"):
            signal = "Own trust center: " + tc_note.split(": ", 1)[1]
            signal_url = "https://" + tc_note.split(": ", 1)[1].split(",")[0]
        elif f["trust_platform"]:
            signal = (f"Trust center runs on {f['trust_platform']}, which sells AI questionnaire answering; "
                      "no dated bank or credit union announcement found in the last 12 months")
            signal_url = f["trust_platform_url"]
        elif trust_unknown:
            signal = "Trust center status unknown: " + tc_note.split(": ", 1)[1]
            signal_url = f["soc2_url"]
        else:
            signal = ("No self-serve trust center found (trust. and security. subdomains and /trust, /security pages checked); "
                      "SOC 2 is stated on a regular web page, so documents are likely sent on request")
            signal_url = f["soc2_url"]

        assumptions = ["ZoomInfo's headcount and HQ are current"]
        if not has_trust_center and not trust_unknown:
            assumptions.append("no trust center means security documents are sent by hand on request")
        if f["trust_platform"] in SCRIPT_RENDERED_PLATFORMS:
            assumptions.append(f"a {f['trust_platform']} trust center suggests access to its questionnaire feature (often a paid add-on)")

        if rv.get("segment_note"):
            assumptions.append("bank market: " + rv["segment_note"])
        unknowns = ["who answers questionnaires today and how many arrive a month",
                    "parent company not checked in a database (none shown on the company site)"]
        if not j.get("ats"):
            unknowns.append("job board not on Greenhouse, Lever or Ashby, so open jobs were not read")
        l = li.get(d, {})
        li_emp = int(l["linkedin_employee_count"]) if l.get("linkedin_employee_count", "").isdigit() else None
        if li_emp is None:
            unknowns.append("no LinkedIn headcount to cross-check")
        elif not (MIN_EMP <= li_emp <= MAX_EMP):
            assumptions.append(f"LinkedIn shows {li_emp} employees, outside the range; ZoomInfo's {emp} used")
        if emp <= MIN_EMP * 1.1 or emp >= MAX_EMP * 0.9:
            assumptions.append(f"ZoomInfo headcount {emp} is at the edge of the {MIN_EMP} to {MAX_EMP} range" +
                               (f" (LinkedIn shows {li_emp})" if li_emp else ""))
        elif li_emp and MIN_EMP <= li_emp <= MAX_EMP and (li_emp <= MIN_EMP * 1.1 or li_emp >= MAX_EMP * 0.9):
            assumptions.append(f"LinkedIn headcount {li_emp} is near the edge of the {MIN_EMP} to {MAX_EMP} range "
                               f"(ZoomInfo shows {emp}); kept and flagged")
        if rv.get("evidence_note"):
            unknowns.append(rv["evidence_note"])
        if trust_unknown:
            unknowns.append("trust center: " + tc_note.split(": ", 1)[1])
        if has_trust_center and not f["trust_platform"]:
            unknowns.append("trust center platform could not be identified")

        bank = bank_evidence(d, f)
        accounts.append({
            "Company name": c["company"], "Domain": d,
            "HQ location": ", ".join(x for x in (s["hq_city"], s["hq_state"], s["hq_country"]) if x),
            "Company size": f"{emp} employees (ZoomInfo); {li.get(d, {}).get('linkedin_employee_count', 'n/a')} on LinkedIn",
            "Geography and company size evidence": f"ZoomInfo company record (search by domain, {SIZE_DATA_DATE}): HQ {s['hq_city']}, {s['hq_state']}, {s['hq_country']}; {emp} employees. LinkedIn company page {li.get(d, {}).get('linkedin_company_url', '')}: {li.get(d, {}).get('linkedin_size_band', '')}, {li.get(d, {}).get('linkedin_employee_count', '')} employees, HQ {li.get(d, {}).get('linkedin_hq', '')}. {bank}" if bank else
                f"ZoomInfo company record (search by domain, {SIZE_DATA_DATE}): HQ {s['hq_city']}, {s['hq_state']}, {s['hq_country']}; {emp} employees. LinkedIn company page {li.get(d, {}).get('linkedin_company_url', '')}: {li.get(d, {}).get('linkedin_size_band', '')}, {li.get(d, {}).get('linkedin_employee_count', '')} employees, HQ {li.get(d, {}).get('linkedin_hq', '')}. {rv.get('bank_evidence_note', '')}".rstrip(),
            "SOC 2 Type II source URL": f["soc2_url"],
            "SOC 2 supporting evidence / excerpt": best_quote(f["soc2_url"], f["soc2_excerpt"], rv.get("quote_override", "")),
            "Verification date": TODAY,
            "Additional priority signal": signal, "Signal source URL": signal_url,
            "Priority": f"{tier} (score {score})", "Priority rationale": "; ".join(parts),
            "Assumptions": "; ".join(assumptions), "Unknowns": "; ".join(unknowns),
            "_score": score, "_dated": 1 if rv.get("evidence_note") else 0, "_why": rv.get("why_short", ""),
        })

    accounts.sort(key=lambda r: (-r["_score"], r["_dated"], abs(int(r["Company size"].split()[0]) - 275)))
    with open(D("data", "priority_order.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["rank", "company", "domain", "priority", "hq", "staff", "why"])
        for i, r in enumerate(accounts, 1):
            w.writerow([i, r["Company name"], r["Domain"], r["Priority"], r["HQ location"].replace(", United States", ""),
                        r["Company size"].split()[0], r["_why"]])
    with open(D("data", "funnel.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(funnel[0].keys())); w.writeheader(); w.writerows(funnel)
    cols = [k for k in accounts[0] if not k.startswith("_")]
    os.makedirs(D("output"), exist_ok=True)
    with open(D("output", "Target_Accounts.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(accounts)
    write_xlsx(accounts, cols)
    kept = sum(1 for r in funnel if r["decision"] == "keep")
    left = len(funnel)
    with open(D("data", "funnel_steps.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["step", "dropped", "left"]); w.writerow(["candidates", 0, left])
        for step in ("step 1", "step 2", "step 3", "step 4"):
            n = sum(1 for r in funnel if r["reason"].startswith(step)); left -= n
            w.writerow([step, n, left]); print(f"{step}: dropped {n}, left {left}")
    print(f"{len(funnel)} candidates -> {kept} kept; tiers: " +
          ", ".join(f"{t} {sum(1 for a in accounts if a['Priority'].startswith(t))}" for t in "ABC"))


def write_xlsx(rows, cols):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
    except ImportError:
        print("openpyxl not installed: CSV written, xlsx skipped")
        return
    wb = Workbook(); ws = wb.active; ws.title = "Target Accounts"
    ws.append(cols)
    for r in rows:
        ws.append([r[c] for c in cols])
    widths = [20, 18, 22, 14, 48, 40, 60, 14, 60, 40, 12, 70, 45, 45]
    for i, wdt in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = wdt
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="1F3A5F")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"
    wb.save(D("output", "Target_Accounts.xlsx"))


if __name__ == "__main__":
    main()
