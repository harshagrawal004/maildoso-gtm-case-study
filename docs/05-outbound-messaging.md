# 05. Outbound Messaging

## Initial Email

Sent to the security or technology owner (CISO, CTO, head of security). Executive register, 60 words at most.

```
Subject: the next bank questionnaire

Hi {{firstName}},

When a new bank or credit union sends its security questionnaire, how much of it is actually new?

Our tool drafts those answers from your SOC 2 report and policies. Test it on one you've already completed, without sharing your approved answers, then compare the two. No cost, NDA signed first.

Can I send how the test works?

{{sendingAccountFirstName}}
```

## Follow-up Email

Day 3, in the same thread. A different reason to reply (the risk of a wrong answer), 50 words at most.

```
Subject: Re: the next bank questionnaire

{{firstName}}, the risk is one wrong drafted answer reaching a bank.

The tool cites its sources, flags what needs an SME, and your team approves every answer. Testing it on a questionnaire you've already completed shows where it falls short.

Want me to send the test steps?

{{sendingAccountFirstName}}
```

## Personalized Initial Email

Selected company: **Glia** (glia.com), priority A. Recipient: Devin Milroy, Senior Manager, IT & Compliance. Manager register, 90 words at most.

```
Subject: the next bank questionnaire

Hi Devin,

Whoever fills Glia's open GRC role takes on the security questionnaires. When the next bank or credit union sends one, how much of it is actually new?

Our tool drafts the answers from your SOC 2 report and policies. It cites its sources, flags what needs an SME, and your team approves every answer.

You can test it on one your team has already completed, without sharing your approved answers, then compare the two. No cost, NDA signed first.

Can I send how the test works?

{{sendingAccountFirstName}}
```

## What a Yes Gets

Both emails ask for permission to send one thing, so that thing is written before launch. A person sends it by hand, within business hours in the prospect's time zone, with the NDA attached.

```
{{firstName}}, here is how the test works.

1. We sign an NDA before anything is shared. Yours or ours, attached.
2. You pick one questionnaire from a bank or credit union that you already completed, and take its name out.
3. You share what the answers came from, your SOC 2 report and the policies you choose. The answers you approved stay with you.
4. The tool drafts the questionnaire, cites its sources and flags the questions that need an SME.
5. You compare the draft with your approved answers, and we go through the result together.

There is no cost. Does Tuesday or Thursday morning your time work to pick the questionnaire?
```

The two days are examples. The sender offers two real times in the prospect's time zone (Part 6).

## Messaging Rationale

**Recipient, fact, offer.** For Glia, the three line up:
- **Who:** Devin Milroy runs IT and compliance. He took the role in November 2026 (LinkedIn).
- **The fact:** Glia has an open Senior GRC Specialist role, posted or updated the same month. Its duties include "Lead security discussions with enterprise customers, including deep-dive reviews and security questionnaires" ([job post](https://jobs.ashbyhq.com/glia/50e30653-a164-4c51-bd29-42c8fa27506f), 12 November 2026). The email's first line rests on it: whoever fills the role takes on the questionnaires. It says what the post means for his team and does not quote it, because a job post recited back reads as a data pull. The post was live on 12 December 2026. It is checked again on the send day, and the generic first line is used if the role has closed.
- **What is asked, not claimed:** the post does not say how many questionnaires arrive, how much of each repeats, or whether they reach Devin's desk. So the email asks how much of the next one is new instead of telling him. Glia's SOC 2 Type 2 is on its own security page (Part 2), so "your SOC 2 report" is a fact.
- **Why the offer fits him:** the pilot needs a questionnaire Glia already answered and the answers it approved, and both sit with security and compliance. A compliance manager vets any vendor that would hold Glia's SOC 2 report, so the email says the NDA is signed first and that the approved answers are not shared. Taking the customer's name out is in the reply steps.

**Why these words.**

| Choice | Reason |
|---|---|
| Subject and first line read as one thought | The inbox shows "the next bank questionnaire" and then "When a new bank or credit union sends its security questionnaire, how much of it is actually new?". The first line also makes sense without the subject. The reader answers it from memory before deciding whether to open |
| A question, not a claim | We have no source for how much of any one company's questionnaires repeat, so the email does not say. The reader supplies the number, and it is the same number the pilot measures |
| "a new bank or credit union" | The segment's reason for the pain. Bank regulators expect a bank to review a vendor's security before signing and to keep monitoring after (2023 Fed, FDIC and OCC guidance), and credit unions follow NCUA's vendor due diligence letters. Every company on the list sells to them, so the generic email can say it |
| One sentence for the product | It drafts answers from their SOC 2 report and policies. Both are in the brief's list of sources. No customers, results or accuracy figures, because none are verified |
| The test is the proof, so it has to be a fair one | The brief's pilot compares a draft with answers the prospect already approved. If the tool were given those answers first, a match would prove nothing. So the email says the approved answers are not shared: the draft comes from the SOC 2 report and policies, and the prospect keeps the answers to compare against (Part 1, offer refinement 3) |
| "No cost", "NDA signed first" | The pilot is free, and a SOC 2 report and security policies describe the company's controls. The cost and the safeguard are stated before the reader has to ask. The NDA can be theirs or ours |
| CTA "Can I send how the test works?" | A yes costs the reader nothing and shares nothing. The steps, the NDA and the meeting times arrive in the reply ("What a Yes Gets"), which is where the conversation the brief asks for starts |
| Follow-up on a different value | Email 1 is about the hours spent writing answers again. Email 2 names the reason a security leader distrusts drafted answers and gives three of the product's controls from the brief: sources cited, questions flagged for an SME, and approval left with their team. It restates the test in one line, so it stands alone for a reader who skipped Email 1 |
| "shows where it falls short" | Said plainly because it is true, and because a reader tired of AI claims trusts a tool that states its limit |
| "an SME" | The reader's own word for the expert who signs off an answer, and the brief's |
| Executive register for Email 1, manager register for Glia | A CISO or CTO gets the question and the test in under 60 words. A compliance manager gets the product's controls and the test in under 90 |
| No links, no attachments, first name only, lowercase 2 to 4 word subjects, no colons or dashes | Deliverability and the look of a note typed by a person |

**Sender.** The brief gives the fictional product no name, so the emails show only the sending platform's first-name field. In a live campaign the signature carries the sender's full name, title and company, which matters to a reader being asked about security documents. Each email also ends with a one-line opt-out and the sender's postal address, set in the sending tool (Part 6) and left out of the word counts here.

**Personalisation by tier.** A and B accounts get a first sentence built from their verified fact (a job post or a new bank or credit union customer), written from the `Additional priority signal` column, and the generic first line when there is no dated fact. Most C accounts show a trust center on a platform that sells questionnaire answering, so they may already have the feature (an assumption). For them the angle changes to comparing our draft with what their current tool produces, tested as its own variant.
