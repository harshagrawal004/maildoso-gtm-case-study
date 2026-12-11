"""Write the evidence behind each kept company: the visible text of the page that states SOC 2 Type II,
with the URL, the time it was read and a SHA-256 of the saved HTML, so any quote in the table can be checked
against exactly what was read.

Output: evidence/manifest.csv and evidence/<domain>.txt
Usage:  python3 scripts/export_evidence.py
"""
import csv, glob, hashlib, html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = lambda *x: os.path.join(ROOT, *x)


def saved_page(url):
    for meta in glob.glob(P("data", "pages", "*", "*.json")):
        m = json.load(open(meta))
        if url.rstrip("/") in (m["url"].rstrip("/"), m["final_url"].rstrip("/")):
            return m, open(meta[:-5] + ".html", "rb").read()
    return None, b""


def main():
    os.makedirs(P("evidence"), exist_ok=True)
    rows = []
    for r in csv.DictReader(open(P("output", "Target_Accounts.csv"))):
        meta, raw = saved_page(r["SOC 2 Type II source URL"])
        body = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw.decode("utf-8", "ignore"))
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", body))).strip()
        quote = r["SOC 2 supporting evidence / excerpt"].strip(". ")
        found = quote.replace("...", "").strip() in re.sub(r"[​-‍﻿]", "", text)
        with open(P("evidence", r["Domain"] + ".txt"), "w") as fh:
            fh.write(f"URL: {r['SOC 2 Type II source URL']}\nRead at (UTC): {meta['fetched_at'] if meta else 'n/a'}\n"
                     f"HTTP status: {meta['status'] if meta else 'n/a'}\nSHA-256 of saved HTML: {hashlib.sha256(raw).hexdigest()}\n\n{text}\n")
        rows.append({"company": r["Company name"], "domain": r["Domain"], "url": r["SOC 2 Type II source URL"],
                     "read_at_utc": meta["fetched_at"] if meta else "", "sha256_html": hashlib.sha256(raw).hexdigest(),
                     "quote_found_in_text": "yes" if found else "no", "quote": r["SOC 2 supporting evidence / excerpt"]})
    with open(P("evidence", "manifest.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} evidence files; quotes found in saved text: {sum(r['quote_found_in_text'] == 'yes' for r in rows)}")


if __name__ == "__main__":
    main()
