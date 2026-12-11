# Outbound pilot: security questionnaire automation for software vendors to US banks and credit unions

Case study for the Head of GTM Engineering (Done-for-You Outbound) role at Maildoso. Harsh Agrawal.

**Time spent:** about 4 hours 5 minutes.

**The bet:** software companies whose customers are US banks and credit unions answer long security questionnaires deal after deal, because bank regulators expect banks to review each vendor's security before signing and after. They are the buyers most likely to want a free pilot on one past questionnaire.

## The brief, part by part

| Part | What was asked | Answer in one line | Where | Status |
|---|---|---|---|---|
| 01 | Segment, exclusions, priority signals, changes to constraints or offer | US software vendors (50 to 500 staff) selling to banks and credit unions; scored on dated public signals; offer asks for a questionnaire from a bank or credit union, puts an NDA first and keeps the approved answers out of the draft | [docs/01-segment-and-icp.md](docs/01-segment-and-icp.md) | Done |
| 02 | 15 to 20 companies with SOC 2 Type II proof, size and HQ evidence, a priority fact, priority | 15 companies, each with its own SOC 2 Type II statement quoted word for word, two headcount sources, a priority fact with its source; 1 A, 8 B, 6 C | [docs/02-target-accounts.md](docs/02-target-accounts.md), [output/Target_Accounts.csv](output/Target_Accounts.csv) | Done |
| 03 | One contact at each of the five most promising companies | Security, compliance or technology owner at each, confirmed on a second source; 4 of 5 work emails verified, the fifth found on a second source and marked not confirmed | [docs/03-contacts.md](docs/03-contacts.md), [output/Target_Contacts.csv](output/Target_Contacts.csv); with emails: [view-only sheet](https://docs.google.com/spreadsheets/d/1qbvqAPApCveGYzmXC8cab1BGKYQkM4j75ZQJvOcrLuo) | Done |
| 04 | End-to-end workflow, one stage built to re-run, inputs, outputs, checks, manual steps, limits, cost to 1,000 | 8-stage workflow; the SOC 2 fit check is built and re-runs from an empty folder in under 4 minutes with no API keys; cost table splits measured from estimated | [docs/04-workflow-and-prototype.md](docs/04-workflow-and-prototype.md), [scripts/](scripts/) | Done |
| 05 | First email, follow-up, a personalised first email, messaging rationale | 58-word first email for security and technology owners, a 46-word follow-up on a new reason, a Glia version for its IT & Compliance lead built on what its open GRC role shows, and the reply a yes gets; every claim from the brief or a cited source | [docs/05-outbound-messaging.md](docs/05-outbound-messaging.md) | Done |
| 06 | One-page launch and five-client delivery memo, service economics | Hypothesis with a stop rule, a qualified-meeting definition, reply handling and handoff, what decides a change, a five-client model, and economics built on Maildoso's own mailbox prices | [docs/06-launch-and-delivery-memo.md](docs/06-launch-and-delivery-memo.md) | Done |

## Limits and next steps

All six parts are complete. Inside them, these limits are stated where they apply:

- **Stage 8 of the workflow (the upload file for the sending tool) is not built.** It is the next step: one row per contact with the verified fact, its source, score, persona and email status, after a suppression and duplicate check ([docs/04](docs/04-workflow-and-prototype.md)).
- **28 of 52 candidates were dropped for no readable SOC 2 Type II statement on their own site,** some because their trust center shows no text to a plain page read. Next: a browser-based reader for those pages ([docs/04](docs/04-workflow-and-prototype.md), Limitations).
- **One work email of five could not be confirmed.** The first source did not have it and a second one did, but the company's domain accepts all mail, so it is marked not confirmed ([docs/03](docs/03-contacts.md)).

## Run it

Python 3.9+ and `curl`; no API keys. `pip install openpyxl` only if you want the `.xlsx` copies.

```
sh scripts/run_all.sh
```

Reads every candidate's website, finds and quotes its SOC 2 Type II statement, reads public job feeds, applies the rules in order, scores, and writes the tables. Details in [docs/04-workflow-and-prototype.md](docs/04-workflow-and-prototype.md).

## What is where

| Folder | Holds |
|---|---|
| `docs/` | The written answers, one file per part |
| `output/` | Target Accounts and Target Contacts, in the template's columns (`.xlsx` and `.csv`) |
| `data/` | Inputs (candidates, hand decisions with reasons, signals, headcounts) and every intermediate file, including `funnel.csv` with the reason each of the 52 candidates was kept or dropped |
| `evidence/` | The text of each page quoted in the table, the time it was read and a SHA-256 of the saved page |
| `scripts/` | The pipeline |

## Submission checklist

| Item | Where |
|---|---|
| Segment selected and justified | [docs/01](docs/01-segment-and-icp.md) |
| Exclusion and prioritization criteria defined | [docs/01](docs/01-segment-and-icp.md) |
| Sample of 15 to 20 companies prepared | 15, [output/Target_Accounts.csv](output/Target_Accounts.csv) |
| Sources supporting company facts provided | A URL for every fact in the table; page text behind every SOC 2 quote in [evidence/](evidence/) |
| Contacts identified for five priority companies | [output/Target_Contacts.csv](output/Target_Contacts.csv) |
| End-to-end workflow outlined | [docs/04](docs/04-workflow-and-prototype.md) |
| Reproducible working prototype implemented | [scripts/](scripts/), tested from an empty folder |
| Run instructions included | Above, and [docs/04](docs/04-workflow-and-prototype.md) |
| Cost estimate for scaling to 1,000 companies prepared | [docs/04](docs/04-workflow-and-prototype.md), measured and estimated in separate columns |
| Initial email, follow-up, and personalization example prepared | [docs/05](docs/05-outbound-messaging.md) |
| Campaign launch and multi-client delivery memo prepared | [docs/06](docs/06-launch-and-delivery-memo.md) |
| All links and supporting materials are accessible for review | Every file is in this repository; the contacts sheet is view-only by link |
| Tested in an Incognito / Private browser window | Repository and sheet opened without signing in |
| Link ready to submit | This repository, plus the contacts sheet as an additional link |
