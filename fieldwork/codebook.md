# Resident survey entry and interpretation

Use the blank survey-entry.csv as the master template. From the project root, copy it to a fresh private file before entering any answers, for example with `cp -n fieldwork/survey-entry.csv data/private/survey-responses.csv`. Keep the master empty. Enter one row per consenting form. Mix returns first and assign consecutive codes such as S001. Write the code on the sheet for checking. Keep no identity key or interview-to-survey crosswalk.

| Column | Paper item | Permitted values in printed order |
|---|---|---|
| participant_code | Collector only | S plus a unique sequential number, padded to at least three digits |
| consent | Agreement box | yes. Exclude forms lacking explicit agreement. |
| hall | Q1 | gents, ladies, skip |
| requested | Q2 | yes, no, skip |
| first_route | Q3 | custodian, guild_grc, dean, other, unknown |
| outcome | Q4 | offered, waitlisted, declined, awaiting, unknown |
| rule_explanation | Q5 | clear, partial, none, unknown |
| review_route_known | Q6 | yes, no, unknown |
| information_priority | Q7 | availability, rules, reason, review_contact, other, unknown |

An explicit “Prefer to skip” is `skip`. A blank applicable item is `missing`. Two ticks without a clear correction are `ambiguous`. The printed “Unsure” and “Cannot recall” map to `unknown`. For Q3–6 enter `na` when Q2 is “no” or “skip”. If Q2 is missing or ambiguous, preserve visible Q3–6 responses and mark blank ones missing. Exclude those cases from analyses explicitly limited to confirmed applicants. If Q2 rules out Q3–6 but a respondent answered them, retain the sheet privately for checking and follow the skip rule for entry. Never turn a blank into “no”.

Check every row against its coded sheet a second time. Check the header, unique codes, allowed values and skip rules. Keep identifiable material out of transcriptions. Count survey forms separately from distinct field participants and report the number answering each item. Q3–6 refer to the respondent's most recent request. A reported waitlist or offer gives their reported stage, without establishing occupancy. Present grouped counts and missingness. Combine or omit small cells if a participant could be recognised.
