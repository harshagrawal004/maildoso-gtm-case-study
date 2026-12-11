# 04. Workflow & Working Prototype

## End-to-End Workflow

From a list of company websites to a campaign-ready record. Stages 2, 4 (jobs) and 5 run as scripts with no API keys; the others use data-provider searches that cost no credits, or a person's judgement, and every hand decision is written to a file the build reads.

| # | Stage | How | Output | In this run |
|---|---|---|---|---|
| 1 | Discovery | Web searches for SOC 2 Type II statements by bank and credit union software vendors, plus known vendors. At scale: a company search filtered to US, 50 to 500 staff, industry keywords (banks, credit unions) | `data/candidates.csv` | 52 candidates |
| 2 | **Fit check (built for re-runs)** | `fit_check.py` reads each homepage and its security or trust pages; finds a SOC 2 Type II statement in the company's own words; flags Type I or "in progress"; detects trust centers on questionnaire-automation platforms; counts bank wording | `data/fit_check.csv`, saved pages | 24 of 52 state SOC 2 Type II on their own site |
| 3 | Size and HQ | ZoomInfo company search and LinkedIn company data via Clay (no credits), two sources per company | `data/size_hq.csv`, `data/size_linkedin.csv` | 7 dropped on size |
| 4 | Signals | `job_signals.py` reads public job feeds (Greenhouse, Lever, Ashby) for security review work; dated bank or credit union announcements found by web search, each link opened | `data/job_signals.csv`, `data/news_signals.csv` | 3 of the 15 have a matching job; 8 have an announcement |
| 5 | Rules and score | `build_accounts.py` applies the Part 1 rules in a fixed order, scores, ranks, writes the template table and a funnel with a reason for every drop | `output/Target_Accounts.*`, [data/funnel.csv](../data/funnel.csv) | 15 kept: A 1, B 8, C 6 |
| 6 | Contact | Persona order: security or compliance lead, then CTO, then the engineering lead who runs the controls. ZoomInfo search for names, Clay (LinkedIn) for current title and start date, the company's own page where one exists | `data/contacts.csv` | 5 contacts; 3 corrected or confirmed by the second source |
| 7 | Email | Instantly Lead Finder by exact name and company domain: count and preview first (no cost), then pull one person. Fallbacks, in order: Loopster's finder (no charge), then AI Ark's finder by LinkedIn profile | `output/Target_Contacts.*` | 4 of 5 verified (4 Instantly credits); the fifth found on a domain that accepts all mail (1 AI Ark credit) |
| 8 | Campaign-ready record | One row per contact: verified fact, its source URL, signal, score, persona, email status; suppression and duplicate check before upload | upload CSV | Not built (next step) |

## Implemented Workflow Stage

**Qualification and fit verification (stage 2)**, with the scoring build (stage 5) on top. I built this stage because it is where data quality is won or lost. The brief's baseline is a public statement *by the company itself*, and that cannot be bought from a database: a field saying "SOC 2: yes" does not show who said it, which type, or when. The script keeps the evidence itself: the quote, the URL, the time it was read and a copy of the page. It is also the most expensive stage to do by hand: the script reads up to 15 pages per company.

## Prototype / Repository / Workflow Export

Repository: https://github.com/harshagrawal004/maildoso-gtm-case-study . Contents: `scripts/` (five Python scripts and `run_all.sh`), `data/` (inputs), `output/` (tables), `evidence/` (the text of each page behind each quote, with a SHA-256 of the saved HTML).

## How to Run

Python 3.9+ and `curl`. No API keys. Optional: `pip install openpyxl` for the `.xlsx` copies.

```
sh scripts/run_all.sh
```

That runs, in order:

```
python3 scripts/fit_check.py data/candidates.csv data/fit_check.csv   # add --offline to re-run from saved pages
python3 scripts/job_signals.py data/candidates.csv data/job_signals.csv
python3 scripts/build_accounts.py
python3 scripts/build_contacts.py
python3 scripts/export_evidence.py
```

Tested from an empty folder: the full run took 3 minutes 36 seconds for 52 candidates and reproduced the same 15 companies, the same scores and order, and the same table, field by field.

## Input Data

| File | What it holds | Where it comes from |
|---|---|---|
| `candidates.csv` | company, domain, how it was found, optional known statement URL | Discovery |
| `size_hq.csv`, `size_linkedin.csv` | HQ and headcount from two sources | ZoomInfo and Clay searches (no credits) |
| `news_signals.csv` | Dated bank or credit union announcement, URL | Web search; each link opened and the date read on the page |
| `manual_review.csv` | Decisions a script cannot make (an agency, a large parent, customer type), product note, hand-picked quote, trust-center note | A person, with the reason written down |
| `contacts.csv` | Chosen contact, two sources, rationale, alternate, email and status | Stages 6 and 7 |

## Output Data

| File | What it holds |
|---|---|
| `data/fit_check.csv` | Per candidate: SOC 2 Type II found (yes, page data, article only, no), URL, excerpt, Type I or in-progress flag, trust platform, documents on request, bank-term count, pages read, PASS / CHECK / FAIL with a reason |
| `data/job_signals.csv` | Job board found, open jobs, matching job title, URL, date, excerpt |
| [data/funnel.csv](../data/funnel.csv) | Every candidate, kept or dropped, with the step and rule that decided it |
| `output/Target_Accounts.csv/.xlsx` | The 14 template columns, sorted by score |
| `output/Target_Contacts.csv/.xlsx` | The 8 template columns for the top five |
| `evidence/` | Page text behind each quote, read time, SHA-256 of the HTML |

## Data Quality Checks

| Check | What it catches | Caught in this run |
|---|---|---|
| Statement must be on the company's own domain and in its own voice | Blog guides about SOC 2, third-party claims | Sardine's only match was a 2021 blog guide |
| Type I and "in progress" wording flagged, not counted | Companies not yet audited for Type II | Pattern fixed when it missed "SOC 2 Type I and Type II" (Unit21) |
| Trust-center platform detected | Companies that already have questionnaire automation | Unit21 on HyperComply (excluded); 7 on Vanta or SafeBase (scored down) |
| Hand-picked quotes checked word for word against the saved page; a changed page flags the row "re-verify" | Typos and stale quotes | One quote was missing a word and was rejected |
| Every announcement link opened and its date read from the page | Wrong dates in search summaries, publish dates that differ from the release date | Two dates corrected |
| Headcount from two sources | One stale database | Gaps of up to 171 staff (Alloy, 250 against 421); all 15 in range on both |
| Rules applied in a fixed order; every drop has a reason | Silent drops, counts that do not add up | Funnel: 52 to 24 to 17 to 17 to 15 |
| Contacts confirmed by a second source | Stale titles | A wrong CISO name in a search result; a promotion; a CTO who left |
| Emails: verified by Instantly, domain matches the company, LinkedIn on the record matches | Wrong-person or wrong-employer emails | 4 of 4 passed |
| Every final row read by a person | Anything above | Cut-off quotes, a trust center the script missed (Baker Hill), a wrong "no job post" statement where no job board was read |

## Manual Steps

1. Discovery of the candidate list (web search in this run).
2. Pages that need a browser: trust centers built with JavaScript and sites that block scripts (8 of 52, about 15%).
3. Judgement the script cannot make: an agency rather than software, a large parent, customers mainly non-bank lenders.
4. Finding and opening dated announcements.
5. Choosing the contact and confirming them on a second source.
6. Reading every final row before it ships.

## Limitations

- A trust center built with JavaScript (Vanta, SafeBase, TrustCloud) shows no text to a plain page read, so a company may be dropped for having no readable statement when it has one (Lumin Digital, Sardine). A browser-based reader fixes this at about $0.005 a page.
- Pattern matching finds "SOC 2 Type II" and its common spellings; unusual wording can be missed.
- Bank focus is a word count on the homepage plus a human read, not a classifier.
- Ownership was not checked in a corporate database.
- Job boards outside Greenhouse, Lever and Ashby were not read (38 of 52 candidates).
- A statement is evidence at the time it was read; one kept company's statement is from 2020 and is flagged.
- `fit_check.py` reuses saved pages for any URL it has already read; delete `data/pages/` for a fresh read.

## Cost Estimate: Scaling to 1,000 Companies

**1,000 qualified companies.** Measured pass rates: 24 of 52 candidates state SOC 2 Type II on their own site (46%), and 15 of 17 right-sized ones pass the segment rules (88%). With country and size filtered at discovery, 46% x 88% = 41%, so about **2,500 candidates** for 1,000 qualified. The bank-software segment may not hold that many companies; past it, the same workflow extends to the next segment (software sold to insurers or hospitals).

| Cost component | Measured costs (this run, 52 candidates) | Estimated costs (2,500 candidates, 1,000 qualified) | Assumptions |
|---|---|---|---|
| Discovery | $0 (web search) | $0 | Company search on ZoomInfo or Clay (no credits), filtered to US and 50 to 500 staff |
| Fit check, page reads | $0; 100 s for 52 (1.9 s per company) | $0; about 80 min unattended | Same speed and 10 parallel reads |
| Pages that need a browser | 8 of 52 (15%) not readable by plain reads | 385 companies x 3 pages x $0.005 = about $6 | Firecrawl list price, $5 per 1,000 extra credits |
| Size and HQ, two sources | $0 (52 ZoomInfo searches, 2 Clay searches) | $0; about 45 min (rate limit about 1 call a second) | Search calls keep costing no credits |
| Job signals | $0 (public job feeds) | $0 | Only 27% of candidates use Greenhouse, Lever or Ashby |
| Announcements | $0 (17 web searches, each link opened) | About $40 (1,000 x $0.04 news lookup), or about 33 h by hand | PredictLeads-style news lookup price |
| Human review of rows | 15 rows read, 6 hand decisions, fixes listed under Data Quality Checks | About 36 h (2 min per kept company, 1 min per close drop) | Could fall with an LLM pre-read; not measured |
| Contacts | $0 (searches, no credits) | $0 data; about 33 h (2 min per company) | One contact per company |
| Work emails | 4 Instantly credits for 4 verified emails (1.0 each); 4 of 5 found there | 800 to 976 Instantly credits (800 found x 1.0 to 1.22 credits) | 80% hit rate holds; 1.22 per email was measured on an earlier narrow pull |
| Email fallback | $0 (Loopster's finder, no charge, 0 of 1), then 1 AI Ark credit (1 of 1 found, on a catch-all domain) | Up to 200 AI Ark credits (200 x 1 per email found), or up to $0.52 through Loopster (200 x $0.0026) | Charged only when found. Catch-all results stay "not confirmed" and are held back from the first send |
| **Total** | **$0 in cash, 4 Instantly credits, 1 AI Ark credit, 3 min 36 s compute** | **About $47 in tools + 800 to 976 Instantly credits + about 70 to 100 analyst hours (about $1,750 to $2,500 at $25 an hour)** | Labor dominates: the next build is an LLM pre-read of each statement and each contact pick, measured on this sample before trusting it |
