"""Priority signal: does the company have an open job whose description names security review work?

Reads each company's public job board on Greenhouse, Lever or Ashby (their public JSON feeds,
no login, no key) and searches every open job description for wording such as
"security questionnaire", "due diligence", "vendor risk", "RFP" or "SIG".

The board name is found from links on the company's saved homepage and careers page
(data/pages/), or guessed from the domain. Raw feeds are saved under data/jobs/.

Usage:
  python3 scripts/job_signals.py data/fit_check.csv data/job_signals.csv
"""
import csv, glob, html, json, os, re, subprocess, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
KEYWORDS = re.compile(r"security questionnaires?|security reviews?|customer (?:security|due diligence)|"
                      r"vendor (?:risk|due diligence|assessments?)|due diligence (?:requests?|questionnaires?)|"
                      r"\bRFPs?\b|\bRFIs?\b|\bSIG\b|trust center", re.I)
FEEDS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true",
    "lever": "https://api.lever.co/v0/postings/{slug}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}",
}
BOARD_LINK = re.compile(r"(?:boards|job-boards)\.greenhouse\.io/(?:embed/job_board\?for=)?([a-z0-9_-]+)|"
                        r"jobs\.lever\.co/([a-z0-9_-]+)|jobs\.ashbyhq\.com/([a-z0-9_.-]+)", re.I)


def get_json(url):
    try:
        out = subprocess.run(["curl", "-sL", "--max-time", "20", url], capture_output=True, text=True, timeout=25).stdout
        return json.loads(out)
    except Exception:
        return None


def slugs_for(row):
    found = []
    for f in glob.glob(os.path.join(DATA, "pages", "*" + row["domain"], "*.html")):
        for m in BOARD_LINK.finditer(open(f, encoding="utf-8", errors="ignore").read()):
            ats = "greenhouse" if m.group(1) else "lever" if m.group(2) else "ashby"
            found.append((ats, (m.group(1) or m.group(2) or m.group(3)).lower()))
    stem = row["domain"].split(".")[0].lower()
    name = re.sub(r"[^a-z0-9]", "", row["company"].lower())
    for ats in FEEDS:
        for s in {stem, name}:
            found.append((ats, s))
    seen, out = set(), []
    for x in found:
        if x not in seen and x[1] not in ("embed", "jobs"):
            seen.add(x)
            out.append(x)
    return out


def jobs_from(ats, data):
    """Return (title, url, description_text, date) for each open job."""
    jobs = []
    if ats == "greenhouse" and isinstance(data, dict):
        for j in data.get("jobs", []):
            jobs.append((j.get("title", ""), j.get("absolute_url", ""), html.unescape(j.get("content", "")), j.get("updated_at", "")[:10]))
    elif ats == "lever" and isinstance(data, list):
        for j in data:
            text = j.get("descriptionPlain", "") + " " + " ".join(
                l.get("content", "") for l in j.get("lists", [])) + " " + j.get("additionalPlain", "")
            created = datetime.fromtimestamp(j.get("createdAt", 0) / 1000, timezone.utc).strftime("%Y-%m-%d") if j.get("createdAt") else ""
            jobs.append((j.get("text", ""), j.get("hostedUrl", ""), text, created))
    elif ats == "ashby" and isinstance(data, dict):
        for j in data.get("jobs", []):
            jobs.append((j.get("title", ""), j.get("jobUrl", ""), j.get("descriptionPlain", "") or j.get("descriptionHtml", ""), (j.get("publishedAt") or "")[:10]))
    return jobs


def check(row):
    result = {"domain": row["domain"], "company": row["company"], "ats": "", "board": "", "open_jobs": "",
              "signal": "no", "job_title": "", "job_url": "", "job_date": "", "job_excerpt": "",
              "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")}
    os.makedirs(os.path.join(DATA, "jobs"), exist_ok=True)
    for ats, slug in slugs_for(row):
        data = get_json(FEEDS[ats].format(slug=slug))
        jobs = jobs_from(ats, data)
        if not jobs:
            continue
        json.dump(data, open(os.path.join(DATA, "jobs", f"{row['domain']}_{ats}.json"), "w"))
        result.update(ats=ats, board=slug, open_jobs=len(jobs))
        for title, url, desc, date in jobs:
            text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(desc)))
            m = KEYWORDS.search(text)
            if m:
                result.update(signal="yes", job_title=title, job_url=url, job_date=date,
                              job_excerpt=text[max(0, m.start() - 150):m.end() + 150].strip())
                # prefer a security, compliance or solutions role if there are several hits
                if re.search(r"secur|complian|grc|risk|trust|solutions?", title, re.I):
                    break
        break
    return result


def main():
    rows = [r for r in csv.DictReader(open(sys.argv[1])) if r.get("include", "yes") != "no"]
    results = [check(r) for r in rows]
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)
    print(f"{len(results)} companies: board found {sum(1 for r in results if r['ats'])}, signal {sum(1 for r in results if r['signal'] == 'yes')}")


if __name__ == "__main__":
    main()
