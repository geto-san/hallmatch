# Custodian admissions and residence fees

3 December 2026, D7, Phase 5 gate. All transactions in this review used synthetic students, stock and accounts. The build and fee settings are identified by [the SHA-256 manifest](src.sha256).

| Requirement | Check and result |
|---|---|
| Only the custodian operates the hall desk | API tests cover anonymous requests, reviewer credentials, missing operator configuration and retired student receipt routes. The running local desk returned HTTP 401 to an anonymous request for housing records. |
| Record a request made in person or received by email | The Chrome journey signed in, looked up a synthetic student, saved an email-sourced application and displayed a proposed allocation. The corresponding API checks cover the source recorded in the audit. |
| Charge a student on residence registration | The automated finance test found zero entries to deliver after allocation, one after registration and zero new entries on a retry. The independent receiving table held one UGX 350,000 entry for that student. The carry-forward check preserved the original charge on a continuing stay. |
| Keep the desk usable on a phone | The Chrome journey completed the desk workflow, displayed the residence fee, checked the layout at 390 pixels and signed out. |

## Reproduction

Run from the project root. The housing journey uses a disposable database and fixed synthetic inputs. The independent scenario benchmark repeats the registered Phase 4 inputs and seeds 41–43. Its results describe the scenario register only.

```sh
sha256sum -c results/custodian/src.sha256
.venv/bin/pytest -q
.venv/bin/ruff check src tests scripts
node --check src/hallmatch/static/housing.js
.venv/bin/python scripts/benchmark_phase4.py --housing-workflow
.venv/bin/python scripts/benchmark_phase4.py /tmp/hallmatch-custodian-trials.json
```

The [regression suite](tests.txt) passed all 39 tests with one Starlette test-client deprecation warning. The [browser journey](browser.txt) and all six [scenario trials](browser-trials.json) passed.

## Reviewer findings

1. **Who pays and when.** The custodian confirms physical residence before a fee is recorded. The example amount and one-charge-per-continuous-stay assumption need finance confirmation, including exemptions and corrections after checkout.
2. **Institutional integration.** Directory lookup and repeatable finance delivery were exercised against synthetic databases. Posting to a real student statement requires approved account mapping, an institutional interface and confirmation from finance that the posting was accepted.
3. **Field validity.** The allocator still uses the labelled example policy. The revised two-page usability pack asks custodians to complete the workflow. Verified priority rules and observed task performance await fieldwork.
