# HallMatch custodian desk

Decision support for allocating released hall bed spaces at Mbarara University of Science and Technology. The assessed report, its evidence register and the demo kit live in [report/](report/HallMatch_Report.docx), [report/EVIDENCE.md](report/EVIDENCE.md) and [demo/talk-kit.md](demo/talk-kit.md). All demonstration records are SYNTHETIC; no real student data is in the repository.

## Getting started

Python 3.14 with a local virtual environment (it holds no tracked files):

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

Then run the checks:

```sh
pytest -q                                  # 39 tests
ruff check src tests scripts               # lint
coverage run --branch --source=src/hallmatch -m pytest
```

The browser smoke check additionally needs Node and a local Chrome/Chromium; it is optional, and `demo/screenshots/` holds recorded screenshots of the same flows. `pandoc` is not used: the Word report is built with `python-docx` (`python scripts/build_report.py`). MariaDB is optional; see the last section.

Start the desk from the project root with `bash scripts/start_custodian.sh`. Open [HallMatch](http://127.0.0.1:8876/) and enter the value of `HALLMATCH_OPERATOR_KEY` from the private .env file. On a fresh installation, set that variable to a random secret in a private .env. Access to the operational records requires the custodian key. Keys are held in browser memory until sign-out or reload. Set HALLMATCH_HALL to gents or ladies for the assigned hall.

1. **Open a new intake** and enter usable rooms, beds per room and unavailable slots.
2. Under **Applications → Record student**, enter the synthetic student ID. Select **In person / manual** or **By email**. The custodian transcribes relevant fields from a received message; HallMatch does not access an inbox or store email bodies. **Look up student** fills sponsorship and access needs from the directory. Review the details and save. The desk calculates proposed placements immediately using the priority rule and available beds. CSV entry is also available in **Intake settings**.
3. **Finalise allocations** after reviewing the intake. Under **Manage → Register residence**, confirm that the assigned student is staying in the hall. This transition records the registered bed and housing fee in one database transaction. An application, waitlist entry or unconfirmed offer produces no fee.
4. **Residence fees** lists charge references and amounts and downloads a finance handoff. On checkout the bed is released to the next eligible waiter. The original charge remains in the ledger. A continuing resident keeps the same charge reference when carried into another intake.
5. **Rooms** shows physical occupancy. **Intake settings** contains stock management, history, downloads and closure. The separate synthetic scenario register is at /register; use the custodian key to access saved runs.

## University systems boundary

The supplied UGX 350,000 charge is a student-supplied, unverified example. The prototype assumes one charge per continuous registered stay. Amount, currency and assumption are in config/residence-fee.json. Confirm the authorised fee period, reversals and exemptions with finance before institutional use.

The default directory is config/directory-demo.csv. For an authorised **synthetic staging directory**, set HALLMATCH_DIRECTORY_URL in .env to a read-only SQLAlchemy connection. The expected view is hallmatch_student_directory with a unique student identifier, sponsorship (government or private) and access_needs (0 or 1). Only SYN- identifiers are accepted. Directory lookup performs a parameterised read and leaves manual entry available on failure.

Every registered stay creates one housing_fee_outbox row with a unique reference, student ID, hall, intake of first registration, timestamp, amount and currency. This table is also the desk’s local fee ledger. To exercise delivery to a separate simulated finance database, run from the project root:

```sh
set -a
. ./.env
set +a
PYTHONPATH=src .venv/bin/python scripts/sync_residence_fees.py --demo
```

The demonstration writes to data/private/demo-portal.sqlite3. For an agreed staging connection, omit --demo and set HALLMATCH_FINANCE_STAGING_URL to a finance-owned database exposing hallmatch_portal_fee_import with the same fields and primary key. The transfer recognises matching previously delivered entries and reports conflicting entries for reconciliation. Delivery is explicitly invoked; the institution’s finance system must approve and consume that handoff for a charge to appear on a real student statement. No university credentials, live accounts or authorised portal posting interface were supplied.

## Scenario register

Open [the local allocation register](http://127.0.0.1:8876/register). Enter the custodian key, then select **Load example**, adjust either hall's capacity, then **Run allocation**. To exercise upload, choose **Download sample CSV** and select the downloaded file. The fixture and its editable capacity defaults live in data/synthetic/. All applicant rows require the SYNTHETIC label and a unique ID starting with SYN-. The sample CSV header specifies the required fields. An optional attachment_hall column (gents, ladies or blank) records administrative affiliation in the audit snapshot. Only an actual bed claim consumes capacity. Use a plus sign for overlapping categories, an empty category for review, and a blank retained bed for a new application.

Capacity anchors live in `config/halls.yaml` and are marked STUDENT-SUPPLIED, UNVERIFIED; replace them after fieldwork. The concept-note hypothesis, labelled `example-priority-v1`, protects the supplied retained claims, then considers eligible applicants in government, disability and private order. An applicant matching several categories takes the first matching tier. Repeatable ties use the cycle, seed and synthetic ID. Beds within a hall are interchangeable in this example. Bed IDs such as G001-02 mean hall Gents’, room 1, bed 2. Enter unusable slots in **Unavailable bed slots**. A retained bed that conflicts with the inventory requires reconciliation before the run can proceed. Annual release and entitlement are supplied inputs. The competing housing-page hypothesis gives priority for access needs and otherwise uses first come, first served. Both await field confirmation in each hall. The existing simulation tests the concept-note hypothesis. [MUST accommodation guidance](https://www.must.ac.ug/accommodation-and-student-housing/)

The decision register shows the inputs used and the basis for each outcome. In **Review an offer**, choose a waitlisted applicant from the same hall and enter a reason for an override. For a confirmed forfeiture, the register offers the bed to the first remaining eligible person in queue order. Each change stores the previous and resulting entries. Bookmark the run URL or download its JSON audit. Each new allocation is a separate scenario.

## Engine and API

The engine in src/hallmatch/engine.py accepts a validated Scenario and returns decisions. It runs independently of the HTTP and storage layers. To reproduce the bundled example through the JSON command line with the local server running:

```sh
curl -fsS http://127.0.0.1:8876/api/example > /tmp/hallmatch-example.json
PYTHONPATH=src .venv/bin/python -m hallmatch < /tmp/hallmatch-example.json
```

The local [API reference](http://127.0.0.1:8876/openapi.json) describes CSV import, the run snapshot and revision-checked changes. SQLite persists runs at data/private/hallmatch-demo.sqlite3. The same custodian key authorises changes and access to saved runs.

For optional MariaDB testing, set HALLMATCH_DATABASE_URL in .env to a SQLAlchemy mysql+pymysql URL for a disposable local test database. From the root run `bash scripts/mysql_smoke.sh`. The check creates a session-local temporary table and reads back synthetic JSON. To launch the prototype with values from your private .env, run `set -a`, then `. ./.env`, then `set +a` before starting Uvicorn. Use shell-quoted values as needed.

## Reproducing Phase 3

```sh
.venv/bin/pytest -q --hypothesis-show-statistics
.venv/bin/ruff check src tests
node --check src/hallmatch/static/app.js
node scripts/browser_smoke.mjs
```

The browser check uses local Chrome and Node, the default single-operator demo at the address above, and a temporary browser profile. It creates one synthetic run. The automated API checks use temporary SQLite databases. See [Phase 3 checks](results/p3-checks.txt) and [review notes](design/phase3.md).
