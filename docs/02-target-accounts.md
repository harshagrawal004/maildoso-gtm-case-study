# 02. Target Accounts

**15 companies, each with its own SOC 2 Type II statement quoted word for word, HQ and headcount, one priority fact with its source, and a score.** Nine of the facts are dated events (a job post or an announcement); six are a trust center observation read on 2026-12-10. Full table: [output/Target_Accounts.csv](../output/Target_Accounts.csv) (opens as a table in the browser; same columns as the template; .xlsx copy alongside).

| # | Company | Priority | HQ | Staff | Why |
|---|---|---|---|---|---|
| 1 | Glia (glia.com) | A (score 6) | New York, New York | 329 | Hiring a GRC specialist to answer security questionnaires; new credit union customer in January |
| 2 | Alloy (alloy.com) | B (score 4) | New York, New York | 250 | Sales engineers run security reviews; Suncoast CU expanded in May; trust page on Vanta |
| 3 | Tyfone (tyfone.com) | B (score 4) | Portland, Oregon | 140 | Digital banking for credit unions; Ashland CU signed in November; no trust center |
| 4 | Bankjoy (bankjoy.com) | B (score 4) | Royal Oak, Michigan | 60 | Digital banking for banks and CUs; TEN CU signed in October; no trust center |
| 5 | Baker Hill (bakerhill.com) | B (score 3) | Carmel, Indiana | 145 | Loan origination for banks; Beacon Bank expanded in June; own trust center with a due diligence library |
| 6 | interface.ai (interface.ai) | B (score 3) | Palo Alto, California | 120 | Its own job ad says buyers purchase "through committees, security reviews"; trust page on SafeBase |
| 7 | Vergent LMS (vergentlms.com) | B (score 3) | Ridgeland, Mississippi | 100 | Loan management for lenders, including community banks and credit unions; no trust center |
| 8 | KlariVis (klarivis.com) | B (score 3) | Roanoke, Virginia | 50 | Analytics on community bank data; no trust center; 50 staff, at the size limit |
| 9 | Eltropy (eltropy.com) | B (score 3) | Santa Clara, California | 250 | Credit union messaging; ABNB FCU went live on a new product in February; SOC 2 statement dates from 2020 |
| 10 | LoanPro (loanpro.io) | C (score 2) | Farmington, Utah | 184 | Loan servicing and payments; trust pages block scripts, so no trust-center point |
| 11 | Posh (posh.ai) | C (score 1) | Boston, Massachusetts | 100 | AI assistants for CUs; CU*SOUTH network deal in January; trust page on SafeBase |
| 12 | Synctera (synctera.com) | C (score 1) | Palo Alto, California | 94 | Banking-as-a-service; Main Street Bank joined in November; trust page on Vanta |
| 13 | SavvyMoney (savvymoney.com) | C (score 0) | Dublin, California | 139 | Credit score inside digital banking; trust page on SafeBase |
| 14 | Hummingbird (hummingbird.co) | C (score 0) | San Francisco, California | 129 | AML case management; trust page on SafeBase |
| 15 | Engageware (engageware.com) | C (score 0) | Tewksbury, Massachusetts | 100 | Scheduling and AI for banks, insurers and telecoms; trust page on SafeBase |

Months in the table are in 2026; full dates are in the spreadsheet.

Five go to Part 3 for contacts: Glia, Alloy, Tyfone, Bankjoy and Baker Hill (the top five scores; ties broken by current evidence first, then headcount nearer the middle of the range).

## How the 15 were chosen

| Step | Left | Dropped | Rule |
|---|---|---|---|
| Candidates | 52 | | Bank and credit union software vendors from web searches for SOC 2 Type II statements, plus a list of known vendors. Four known non-fits were added to test the filters (three over 500 staff, one security vendor); all four drop at step 1, before the size or segment rule is reached |
| 1. SOC 2 Type II stated by the company on its own site | 24 | 28 | Type I, "SOC 2" without a type, a blog guide, a trust page that only a browser can render, or a blocked site does not count |
| 2. 50 to 500 employees (ZoomInfo company search) | 17 | 7 | 13 to 1,200 staff |
| 3. HQ in the US | 17 | 0 | |
| 4. Segment rules | 15 | 2 | Canopy (customers are mainly non-bank lenders) and Unit21 (trust page on HyperComply, a questionnaire automation tool) |

Every one of the 52 is in [data/funnel.csv](../data/funnel.csv) with the rule that kept or dropped it.

## How the evidence was checked

- **SOC 2 quotes:** read by script from the company's own page, saved, then read by a person. Any hand-picked quote is checked by script against the saved page and rejected if not found word for word. One correction came from this check.
- **Announcements:** each link opened and its date read from the page. Two dates changed: 27 October, not the 23rd a search summary gave, and 12 November for Tyfone, the release's own dateline, not the 17th when the page was published.
- **Job posts:** read from the company's public job board feed (Greenhouse, Lever or Ashby). 7 of the 15 have a board there; 3 jobs name security review work.
- **Headcount and HQ:** ZoomInfo company search by domain and LinkedIn company data (via Clay), two sources per company, both searches with no credits used; raw results saved.
- **Verification date:** 2026-12-10 (UTC) for every row.

## What the scores show

Only Glia reaches A. The -2 for a trust center on Vanta or SafeBase applies to six companies, which may already pay for questionnaire answering and so come after the ones that likely answer by hand. It moves interface.ai from A to B and Posh and Synctera from B to C; SavvyMoney, Hummingbird and Engageware would be C without it. LoanPro is also C: its trust pages block scripts, so the point for having no trust center is not given. The +2 for holding bank customer data applies to all 15, as expected inside this segment; the job post, announcement and trust center signals are what separate them. Vergent LMS also serves non-bank lenders, which its row flags as an assumption. For interface.ai, Synctera and Engageware the two sources name different cities in the same state; the table shows ZoomInfo's.
