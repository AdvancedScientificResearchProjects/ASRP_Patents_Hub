Mission **read**: answer a question from the registry without changing a file. A mistake found while reading becomes
a separate **work** task ([Working with the registry](MAINTAINING.md)). Before adding or moving anything, read [What goes where](PUBLISHING.md).

## Where the answer is

| Question | Look in |
|---|---|
| Which applications exist, their numbers, titles, filing dates | [`metadata.yaml`](../../metadata.yaml) § `applications` (only `publish: yes` entries are public) or the [application cards](../applications/README.md) |
| The stage of an application | the card's **Stage** row: the stage, its source and the date; it is **not confirmed after that date** |
| Is it published by the office? | the card's **Official public record** row; "no official public record linked yet" is not "not published" |
| Why an application has two numbers | the card's **Number history** section |
| Related US copyright registrations | [US copyright registrations](../copyrights/README.md) |
| Linked ASRP studies | the card's **Links** table → ASRP_Research_Hub |
| Machine-readable form | [`docs/data/registry.jsonld`](../data/registry.jsonld), [`llms.txt`](../../llms.txt) |

`metadata.yaml` wins over any prose when they disagree.

## How to say it

- **Application ≠ patent.** Say "patent application KZ …", never "patent", "patented" or "proven". No grant is
  documented (as of the dates on the cards).
- Give every stage **with its date and source**: "substantive examination, per the Kazpatent cabinet as of
  2026-07-14; not confirmed after".
- The applications were **filed by ASRP researchers as individuals**; never say that they belong to the company.
- Do not name inventors or applicants; the hub does not publish them.
- No medical promises: none of the systems is a certified or registered medical device; nothing here is medical advice.
- Application texts, claims and descriptions are not in this repository; do not quote or paraphrase them from
  elsewhere.
