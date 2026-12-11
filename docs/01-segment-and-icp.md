# 01. Segment Selection & ICP

## Selected segment / ICP

**Software vendors whose customers are US banks and credit unions.**

| | Rule | How it is checked |
|---|---|---|
| Company | B2B SaaS, headquartered in the US, 50 to 500 employees | Two sources per row for HQ and headcount: the ZoomInfo company record and the LinkedIn company page |
| Market | Sells mainly to banks and/or credit unions: digital banking, lending, account opening, payments, fraud and AML, banking data | The company's own site says it serves banks or credit unions, or shows bank customers |
| Baseline | The company itself states publicly that it has a SOC 2 Type II report | Link to the statement on its own site or trust page, with a short quote and the date checked |
| Person | Whoever owns customer security reviews: CISO, Head or Director of Information Security, Security and Compliance or GRC lead. At the smaller end, the CTO | Named on the company site or a public profile |

The person matters because they hold the two things the pilot needs: a questionnaire a bank already sent them, and the answers they approved.

## Segment selection rationale

1. **Regulators expect their buyers to review them.** Since June 2023 the Fed, FDIC and OCC have shared one guidance on third-party risk. It says due diligence "typically involves assessing the third party's information security program", that banks "may consider reviewing System and Organization Control (SOC) reports", and that monitoring continues "throughout the duration of a third-party relationship" [1]. Credit unions work to the same kind of expectation from the NCUA [2]. In practice a security review comes with each new bank customer, and reviews continue after signing.
2. **Many buyers, each running its own review.** There are 4,278 FDIC-insured banks [3] and 4,214 federally insured credit unions [4]. A vendor selling to community banks and credit unions answers a separate review for each one.
3. **The forms are long.** The common standard questionnaire, the SIG, has 128 questions in its Lite version and 627 in its Core version (2025) [5].
4. **Higher-risk products get deeper reviews.** The guidance asks for "more comprehensive due diligence" when a vendor "supports higher-risk activities" [1]. Vendors that hold customer data or move money are in that group, which is why the Market row above lists those product types.
5. **The pilot fits without changes.** Every company in the segment already has the inputs the product drafts from: a SOC 2 Type II report, policies, and past bank questionnaires with approved answers.
6. **It can be verified and timed.** These vendors name their market and their bank customers in public. New bank customers are announced in dated press releases, and hiring for security review work shows up in dated job posts.

Also considered: healthcare software selling to hospitals, and any SaaS moving upmarket. I chose banks because the review expectation is written into regulator guidance that applies to every buyer, so the pain is predictable and every claim about it can be checked.

## Exclusion criteria

| Exclude | Why |
|---|---|
| HQ outside the US, or a US office of a foreign company | Brief constraint |
| Fewer than 50 or more than 500 employees | Brief constraint. Within 10% of either limit: kept and flagged, not dropped |
| SOC 2 Type II not stated by the company itself (Type I only, "in progress", or stated only by a third party) | Brief baseline criterion |
| Acquired by a large parent (for example a core banking processor) | Reviews run through the parent's security team, and the headcount no longer reflects who does the work |
| Trust page run on Conveyor or HyperComply | Their core product is AI questionnaire answering [6], so the company already has the solution |
| Sells information-security compliance, questionnaire or vendor-risk software | Competitors, or on the reviewing side, not buyers |
| Banks and credit unions themselves, and consumer fintech apps | They send reviews or face consumers. They are not the vendor answering bank reviews |

## Prioritization criteria

Points from public, dated evidence. Every point has a source. The main fact's URL is in the accounts table; the other announcements and job posts are in `data/news_signals.csv` and `data/job_signals.csv`; the +2 is read from the company's own site.

| Signal | Points | Why it matters |
|---|---|---|
| Open job post that names security questionnaires or security reviews, as a duty or as part of how the company sells | +3 | Direct, dated proof the work exists, in the company's own words |
| Product holds bank customer data or moves money | +2 | Regulator guidance asks for deeper reviews of higher-risk vendors [1] |
| New or expanded bank or credit union relationship announced in the last 12 months | +1 | A recent review happened. An expansion counts too: the guidance says due diligence "should be tailored to the specific activity" [1], so a new product for an existing bank is reviewed again |
| No self-serve trust center found | +1 | Security documents are likely sent by hand on request (assumption) |
| Trust page on Vanta, Drata/SafeBase or Secureframe | -2 | These platforms sell questionnaire answering [7], though often as a paid add-on, so it is lower priority rather than excluded |

**Priority A:** 5 points or more. **B:** 3 or 4. **C:** 2 or fewer. Ties are broken first by evidence strength (a current statement on a live page beats a dated or undated one), then by headcount nearer the middle of the range, where the workload is real but there is no large security team yet (assumption).

## Changes to initial constraints or offer

**Constraints:** all three are kept: US, 50 to 500 employees, SOC 2 Type II stated by the company. One filter is added: the company sells mainly to banks or credit unions.

**Offer:** still a free pilot on one past questionnaire, with three refinements:

1. **Ask for a questionnaire from a bank or credit union.** Those are the reviews the segment answers most often and are usually the longest, so the comparison shows the most work saved.
2. **Sign an NDA, theirs or ours, before they send anything, and let them remove the bank's name.** A SOC 2 report and security policies describe the company's controls. Asking a stranger to accept them is the biggest barrier to saying yes. This changes the process only, not the product.
3. **Draft without the approved answers.** The prospect shares the SOC 2 report and the policies they choose, and keeps the answers they approved. The comparison is then a fair test, not a copy of what the tool was given. In normal use, past questionnaires add to what it drafts from.

No product features, customer results or outcomes are added.

### Sources

1. Interagency Guidance on Third-Party Relationships: Risk Management, Fed, FDIC and OCC, Federal Register 88 FR 37920, June 2023. https://www.govinfo.gov/content/pkg/FR-2023-06-09/html/2023-12340.htm
2. NCUA Letter to Credit Unions 07-CU-13, Evaluating Third Party Relationships. https://ncua.gov/regulation-supervision/letters-credit-unions-other-guidance/evaluating-third-party-relationships
3. FDIC Quarterly Banking Profile, first quarter 2026. https://www.fdic.gov/news/press-releases/2026/fdic-insured-institutions-reported-return-assets-126-percent-and-net
4. NCUA Quarterly Data Summary, 2026 Q2. https://ncua.gov/files/publications/analysis/quarterly-data-summary-2026-Q2.pdf
5. SIG 2025 question counts, Mitratech (a SIG licensee). https://mitratech.com/resource-hub/blog/sig-2025-key-updates-and-considerations/
6. Conveyor product page https://www.conveyor.com/ ; HyperComply product page ("Automate security questionnaires with HyperComply") https://www.hypercomply.com/
7. Vanta Questionnaire Automation https://www.vanta.com/products/questionnaire-automation ; Drata acquiring SafeBase https://drata.com/blog/acquiring-safebase ; Secureframe Trust https://secureframe.com/products/secureframe-trust
