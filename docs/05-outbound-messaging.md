# 05. Outbound Messaging

## Initial Email

Sent to the security or technology owner (CISO, CTO, head of security). Executive register, 60 words at most.

```
Subject: your last security questionnaire

Hi {{firstName}},

How much of it had another bank or credit union already asked?

I work on a tool that drafts those answers from your SOC 2 report, policies and past questionnaires. Under your NDA, test it at no cost on one you already finished and grade it against what you approved.

Can I send how the test works?

{{sendingAccountFirstName}}
```

## Follow-up Email

Day 3, in the same thread. A different reason to reply (the risk of a wrong answer), 50 words at most.

```
Subject: Re: your last security questionnaire

{{firstName}}, the worry with a drafted answer is that it's wrong and reaches a bank.

Each answer cites its source and your team approves it. Run the tool on a questionnaire you already finished and your approved answers show where it falls short.

Want me to send the test steps?

{{sendingAccountFirstName}}
```

## Personalized Initial Email

Selected company: **Glia** (glia.com), priority A. Recipient: Devin Milroy, Senior Manager, IT & Compliance. Manager register, 90 words at most.

```
Subject: questionnaires at glia

Hi Devin,

How much of what Glia's next GRC hire will answer has another bank or credit union already asked?

I work on a tool that drafts those answers from your SOC 2 report, policies and past questionnaires. It cites its sources and flags what needs your experts.

You can test it at no cost on one Glia already finished, with the customer's name removed, and grade it against what you approved. Your NDA comes first.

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
4. The tool drafts the questionnaire, cites a source for each answer and flags the questions that need your experts.
5. You grade the draft against your approved answers, and we go through the result together.

There is no cost. Does Tuesday or Thursday morning your time work to pick the questionnaire?
```

The two days are examples. The sender offers two real times in the prospect's time zone (Part 6).

## Messaging Rationale

**Recipient, fact, offer.** For Glia, the three line up:
- **Who:** Devin Milroy runs IT and compliance. He took the role in November 2026 (LinkedIn).
- **The fact:** Glia has an open Senior GRC Specialist role, posted or updated the same month. Its duties include "Lead security discussions with enterprise customers, including deep-dive reviews and security questionnaires" ([job post](https://jobs.ashbyhq.com/glia/50e30653-a164-4c51-bd29-42c8fa27506f), 12 November 2026). The email's opening question rests on it: the person hired will answer questionnaires. It does not quote the post, because a job post recited back reads as a recruiter's pitch. The post is checked again on the send day, and the generic first line is used if the role has closed.
- **What is asked, not claimed:** the post does not say how many questionnaires arrive, how much of each repeats, or whether they reach Devin's desk. So the email asks how much of the work is repeat questions instead of telling him. Glia's SOC 2 Type 2 is on its own security page (Part 2), so "your SOC 2 report" is a fact.
- **Why the offer fits him:** the pilot needs a questionnaire Glia already answered and the answers it approved, and both sit with security and compliance. A compliance manager vets any vendor that would hold Glia's SOC 2 report, so the email puts his NDA first and works on a questionnaire with the customer's name removed.

**Why these words.**

| Choice | Reason |
|---|---|
| Subject and first line read as one thought | The inbox shows "your last security questionnaire" and then "How much of it had another bank or credit union already asked?". The reader answers it from memory before deciding whether to open |
| A question, not a claim | We have no source for how much of any one company's questionnaires repeat, so the email does not say. The reader supplies the number, and it is the same number the pilot measures |
| "another bank or credit union" | The segment's reason for the pain. Bank regulators expect a bank to review a vendor's security before signing and to keep monitoring after (2023 Fed, FDIC and OCC guidance), and credit unions follow NCUA's vendor due diligence letters. Every company on the list sells to them, so the generic email can say it |
| One sentence for the product | It drafts answers from their SOC 2 report, policies and past questionnaires. All of it is from the brief. No customers, results or accuracy figures, because none are verified |
| The test is the proof | "Grade the draft against what you approved" lets the reader judge the tool on their own answers. It is the brief's pilot and its measure, the manual work saved |
| "under your NDA", "at no cost", "the customer's name removed" | The pilot is free, and a completed questionnaire and a SOC 2 report describe the company's controls. The cost and the safeguards are stated before the reader has to ask |
| CTA "Can I send how the test works?" | A yes costs the reader nothing and shares nothing. The steps, the NDA and the meeting times arrive in the reply ("What a Yes Gets"), which is where the conversation the brief asks for starts |
| Follow-up on a different value | Email 1 is about the hours spent writing answers again. Email 2 names the reason a security leader distrusts drafted answers and gives two of the product's controls from the brief: a source cited for each answer, and approval left with their team. It restates the test in one line, so it stands alone for a reader who skipped Email 1 |
| "your approved answers show where it falls short" | Said plainly because it is true, and because a reader tired of AI claims trusts a tool that states its limit |
| Executive register for Email 1, manager register for Glia | A CISO or CTO gets the question and the test in under 60 words. A compliance manager gets the daily work and how the safeguards protect him, in under 90 |
| No links, no attachments, first name only, lowercase 2 to 4 word subjects, no colons or dashes | Deliverability and the look of a note typed by a person |

**Sender.** The brief gives the fictional product no name, so the emails show only the sending platform's first-name field. In a live campaign the signature carries the sender's full name, title and company, which matters to a reader being asked about security documents. Each email also ends with a one-line opt-out and the sender's postal address, set in the sending tool (Part 6) and left out of the word counts here.

**Personalisation by tier.** A and B accounts get a first sentence built from their verified fact (a job post or a new bank or credit union customer), written from the `Additional priority signal` column, and the generic first line when there is no dated fact. Most C accounts show a trust center on a platform that sells questionnaire answering, so they may already have the feature (an assumption). For them the angle changes to grading our draft against what their current tool produces, tested as its own variant.
