"""Fit check: does each company state SOC 2 Type II on its own site, and what else do its pages show?

For every company in the input CSV it:
  1. reads the homepage and finds likely security / trust / compliance pages
     (links on the homepage, common paths, trust./security. subdomains, the sitemap)
  2. searches those pages for a SOC 2 Type II statement and keeps the exact excerpt and URL
  3. flags Type I only or "in progress" wording, so those are not counted as a pass
  4. detects a trust center run on a platform that already sells questionnaire answering
  5. counts bank and credit union wording on the homepage (segment fit)
  6. notes when security documents are offered only on request (a manual process)

Every page read is saved under data/pages/, so a re-run with --offline gives the same result
from the same evidence. No API keys, no paid services: plain HTTP with curl.

Usage:
  python3 scripts/fit_check.py data/candidates.csv data/fit_check.csv
  python3 scripts/fit_check.py data/candidates.csv data/fit_check.csv --offline
"""
import csv, hashlib, html, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, "..", "data", "pages")
MAX_PAGES = 15          # pages read per company, homepage included
TIMEOUT = 20            # seconds per page

SOC2_TYPE2 = re.compile(r"SOC\s*(?:2|II|two)\s*(?:®|\(R\))?[\s,:\-]*Type\s*(?:II|2|two)\b"
                        r"|Type\s*(?:II|2)\s*SOC\s*(?:2|II)"
                        r"|SOC\s*(?:2|II)\s*(?:®)?[\s,:\-]*Type\s*(?:I|1)\s*(?:and|&|/)\s*(?:Type\s*)?(?:II|2)\b", re.I)
ARTICLE_PATH = re.compile(r"/(blog|resources?|insights|articles?|learn|guides?)/", re.I)
SOC2_TYPE1 = re.compile(r"SOC\s*(?:2|II)\s*(?:®)?[\s,:\-]*Type\s*(?:I|1)\b(?!I)", re.I)
IN_PROGRESS = re.compile(r"(pursuing|in progress|working towards?|underway|in the process of|expect to (?:complete|receive))[^.]{0,80}SOC\s*2|SOC\s*2[^.]{0,80}(in progress|underway|pursuing)", re.I)
ON_REQUEST = re.compile(r"(upon request|on request|request (?:a copy|access|our|the)|under (?:an? )?NDA|contact (?:us|our)[^.]{0,40}(?:report|SOC))", re.I)
BANK_TERMS = re.compile(r"credit unions?|community banks?|financial institutions?|\bbanks?\b", re.I)
PAGE_HINT = re.compile(r"secur|trust|complian|soc-?2|soc2|privacy-and-security|data-protection", re.I)

# A trust center on one of these platforms. Each sells questionnaire answering (see docs/part1-research.md).
TRUST_PLATFORMS = {
    "Conveyor": re.compile(r"conveyor\.(?:com|io)|powered by conveyor", re.I),
    "HyperComply": re.compile(r"hypercomply", re.I),
    "SafeBase (Drata)": re.compile(r"safebase\.io|powered by safebase", re.I),
    "Vanta": re.compile(r"app\.vanta\.com|vanta-trust|trust\.vanta|powered by vanta|vantacdn|cdn\.vanta|\bvanta\b", re.I),
    "Drata": re.compile(r"trust\.drata\.com|drata\.com/trust|powered by drata", re.I),
    "Secureframe": re.compile(r"secureframe\.com/trust|trust\.secureframe|powered by secureframe", re.I),
    "Whistic": re.compile(r"whistic\.com/profile|app\.whistic\.com|powered by whistic", re.I),
    "TrustCloud": re.compile(r"trustcloud\.ai|powered by trustcloud|\btrustcloud\b|trustshare", re.I),
}


def fetch(url, offline):
    """Return (status, final_url, html). Cached on disk by URL."""
    key = hashlib.sha1(url.encode()).hexdigest()[:16]
    host = urlparse(url).netloc or "unknown"
    folder = os.path.join(PAGES, host)
    meta_path = os.path.join(folder, key + ".json")
    body_path = os.path.join(folder, key + ".html")
    if os.path.exists(meta_path):
        meta = json.load(open(meta_path))
        body = open(body_path, encoding="utf-8", errors="ignore").read() if os.path.exists(body_path) else ""
        return meta["status"], meta["final_url"], body
    if offline:
        return 0, url, ""
    os.makedirs(folder, exist_ok=True)
    try:
        out = subprocess.run(["curl", "-sL", "--compressed", "--max-time", str(TIMEOUT), "-o", body_path,
                              "-w", "%{http_code} %{url_effective}", url],
                             capture_output=True, text=True, timeout=TIMEOUT + 5).stdout.split(" ", 1)
        status, final_url = int(out[0] or 0), (out[1] if len(out) > 1 else url)
    except Exception:
        status, final_url = 0, url
    body = open(body_path, encoding="utf-8", errors="ignore").read() if os.path.exists(body_path) else ""
    json.dump({"url": url, "status": status, "final_url": final_url,
               "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}, open(meta_path, "w"))
    return status, final_url, body


def text_of(page):
    page = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", page))).strip()


def excerpt(text, m, width=160):
    return text[max(0, m.start() - width):m.end() + width].strip()


def candidate_urls(domain, home_url, home_html, offline):
    base = f"https://{domain}"
    urls = []
    for href, label in re.findall(r'(?is)<a[^>]+href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', home_html):
        full = urljoin(home_url, href.strip())
        if PAGE_HINT.search(full) or PAGE_HINT.search(text_of(label)):
            host = urlparse(full).netloc.lower()
            if domain in host or "trust" in host or "safebase" in host or "vanta" in host:
                urls.append(full)
    urls += [f"https://trust.{domain}", f"https://security.{domain}"]
    for path in ("/security", "/trust", "/trust-center", "/compliance", "/security-compliance",
                 "/security-and-compliance", "/data-security", "/soc-2", "/legal/security"):
        urls.append(base + path)
    status, _, sitemap = fetch(base + "/sitemap.xml", offline)
    if status == 200:
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sitemap)
        child = [u for u in locs if u.endswith(".xml")]
        if child and len(locs) == len(child):   # a sitemap index: read the first page and post sitemaps
            for c in child[:3]:
                _, _, sub = fetch(c, offline)
                locs += re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sub)
        urls += [u for u in locs if re.search(r"soc-?2|secur|trust|complian", u, re.I) and not u.endswith(".xml")][:6]
    seen, out = set(), []
    for u in urls:
        u = u.rstrip("/")
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def check(row, offline):
    domain = row["domain"].strip().lower()
    result = {"company": row["company"], "domain": domain, "discovery_source": row["discovery_source"],
              "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
              "homepage_status": "", "soc2_type2": "no", "soc2_url": "", "soc2_excerpt": "",
              "soc2_on_own_domain": "", "type1_or_in_progress": "", "trust_platform": "",
              "trust_platform_url": "", "docs_on_request": "", "docs_on_request_excerpt": "",
              "bank_terms_on_homepage": 0, "bank_excerpt": "", "pages_read": 0, "fit_status": "", "fit_reason": ""}
    status, home_url, home = fetch(f"https://{domain}", offline)
    if status != 200 or len(home) < 500:
        status2, home_url2, home2 = fetch(f"https://www.{domain}", offline)
        if status2 == 200 and len(home2) >= 500:
            status, home_url, home = status2, home_url2, home2
    result["homepage_status"] = status
    home_text = text_of(home)
    bank_hits = BANK_TERMS.findall(home_text)
    result["bank_terms_on_homepage"] = len(bank_hits)
    m = re.search(r"credit unions?|community banks?", home_text, re.I) or BANK_TERMS.search(home_text)
    if m:
        result["bank_excerpt"] = excerpt(home_text, m, 90)

    pages = [(home_url, home)]
    known = [u.strip() for u in row.get("known_urls", "").split(";") if u.strip()]
    for url in known + candidate_urls(domain, home_url, home, offline):
        if len(pages) >= MAX_PAGES:
            break
        st, final, body = fetch(url, offline)
        if st == 200 and body:
            pages.append((final, body))
    result["pages_read"] = len(pages)

    type1_hint = ""
    for url, body in pages:
        text = text_of(body)
        if not result["trust_platform"]:
            is_trust_page = PAGE_HINT.search(url) or urlparse(url).netloc.startswith(("trust.", "security."))
            for name, pattern in TRUST_PLATFORMS.items():
                if is_trust_page and (pattern.search(body) or pattern.search(url)):
                    result["trust_platform"], result["trust_platform_url"] = name, url
                    break
        hit = SOC2_TYPE2.search(text)
        is_article = bool(ARTICLE_PATH.search(urlparse(url).path))
        if hit and result["soc2_type2"] == "article-only" and not is_article:
            result["soc2_type2"] = "no"          # a real statement page beats an article mention
        if hit and result["soc2_type2"] == "no":
            result["soc2_type2"], result["soc2_url"] = ("article-only" if is_article else "yes"), url
            result["soc2_excerpt"] = excerpt(text, hit)
            result["soc2_on_own_domain"] = "yes" if domain in urlparse(url).netloc else "no"
            window = text[max(0, hit.start() - 400):hit.end() + 400]
            req = ON_REQUEST.search(window)
            if req:
                result["docs_on_request"] = "yes"
                result["docs_on_request_excerpt"] = excerpt(window, req, 80)
        if not type1_hint and (SOC2_TYPE1.search(text) or IN_PROGRESS.search(text)):
            hit1 = SOC2_TYPE1.search(text) or IN_PROGRESS.search(text)
            type1_hint = f"{url} :: {excerpt(text, hit1, 80)}"
    if result["soc2_type2"] == "no":
        for url, body in pages:
            raw = re.sub(r"\s+", " ", html.unescape(body))
            hit = SOC2_TYPE2.search(raw)
            if hit:
                result["soc2_type2"], result["soc2_url"] = "yes (page data)", url
                result["soc2_excerpt"] = re.sub(r"<[^>]+>|[{}\[\]\"\\]", " ", excerpt(raw, hit, 120))
                result["soc2_on_own_domain"] = "yes" if domain in urlparse(url).netloc else "no"
                break
    if result["soc2_type2"] == "no" and type1_hint:
        result["type1_or_in_progress"] = type1_hint

    # Fit status from what the pages show. Size, HQ and ownership are checked in the next stage.
    if status != 200 or len(home) < 500:
        result["fit_status"], result["fit_reason"] = "CHECK", f"homepage not readable by script (HTTP {status})"
    elif result["trust_platform"] in ("Conveyor", "HyperComply"):
        result["fit_status"], result["fit_reason"] = "FAIL", f"trust center on {result['trust_platform']}, whose core product is questionnaire automation"
    elif result["soc2_type2"] == "article-only":
        result["fit_status"], result["fit_reason"] = "CHECK", "SOC 2 Type II appears only in a blog or resource article; read it to confirm it is the company's own statement"
    elif result["soc2_type2"].startswith("yes") and result["bank_terms_on_homepage"] > 0:
        result["fit_status"], result["fit_reason"] = "PASS", "SOC 2 Type II stated; bank or credit union wording on homepage"
    elif result["soc2_type2"].startswith("yes"):
        result["fit_status"], result["fit_reason"] = "CHECK", "SOC 2 Type II stated; no bank wording on homepage"
    elif result["type1_or_in_progress"]:
        result["fit_status"], result["fit_reason"] = "FAIL", "only SOC 2 Type I or in-progress wording found"
    else:
        result["fit_status"], result["fit_reason"] = "CHECK", "no SOC 2 Type II statement found on pages read (may be on a script-rendered trust page)"
    return result


def main():
    src, dst = sys.argv[1], sys.argv[2]
    offline = "--offline" in sys.argv
    rows = list(csv.DictReader(open(src)))
    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda r: check(r, offline), rows))
    with open(dst, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)
    counts = {}
    for r in results:
        counts[r["fit_status"]] = counts.get(r["fit_status"], 0) + 1
    print(f"{len(results)} companies -> {dst}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()
