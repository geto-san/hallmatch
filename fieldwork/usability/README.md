# Frozen-prototype usability session

On D8 (4 December), record the exact frozen version by saving a SHA-256 manifest of src/ privately. On D9 (5 December), print housing-session.pdf for the expanded portal, one copy of page two per participant. Invite custodians for the operational tasks. GRC and resident participants can comment on a demonstration and its explanations. Record that feedback separately from hands-on custodian SUS scores. Record the actual date, version, roles represented and participant count. Follow the consent and tasks on page one. Keep paper forms secure and keep anonymous notes and electronic entries in data/private/. Remove or anonymise raw records after submission.

Copy responses.csv into data/private/ before entering data. Use a unique anonymous code for each consenting participant who returns a form. Leave role blank if withheld and any skipped or ambiguous item blank. Keep optional auditability comments separately and remove identifying details. Run from the project root:

```sh
.venv/bin/python scripts/score_sus.py data/private/responses.csv
```

Share the anonymised responses or scoring summary, actual session date, frozen version, roles represented and any task difficulties. The score is on a 0–100 scale. Only complete forms contribute to the mean, median and range. Report both complete and incomplete counts. For a small group describe this session only. The original register-only session remains in session.pdf. Rebuild the expanded pack with `pdflatex -output-directory=/tmp fieldwork/usability/housing-session.tex`.
