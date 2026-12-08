"""Black-box acceptance observations for the Phase 2 trace; see results/PROTOCOL.md."""

import json
from collections import Counter
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from hallmatch.web import make_app

SAMPLE = (
    Path(__file__).resolve().parents[1] / "data/synthetic/applicants.csv"
).read_text()


@pytest.fixture
def client(tmp_path):
    with TestClient(
        make_app(f"sqlite:///{tmp_path}/acceptance.db", operator_key="test-op"),
        headers={"Authorization": "Bearer test-op"},
    ) as c:
        yield c


@pytest.fixture
def observe(request):
    """Persist both sides of each comparison in pytest's JUnit evidence."""

    def compare(actual, expected):
        for key, value in (
            ("case", request.function.__doc__),
            ("expected", expected),
            ("actual", actual),
        ):
            request.node.user_properties.append(
                (key, json.dumps(value, ensure_ascii=False))
            )
        assert actual == expected

    return compare


def run(client, example):
    res = client.post("/api/runs", json=example)
    res.raise_for_status()
    return res.json()


def change(client, saved, **values):
    payload = {
        "revision": 0,
        "action": "override",
        "source": "SYN-002",
        "target": "SYN-004",
        "reason": "Synthetic reassignment",
        **values,
    }
    return client.post(f"/api/runs/{saved['id']}/changes", json=payload)


def test_tc01(client, example, observe):
    """TC-1 | FUNC.1 | Equivalence classes | Import sample and submit; repeat last CSV row."""
    rows = client.post("/api/import", json={"csv": SAMPLE}).json()
    saved = run(client, {**example, "applicants": rows})
    duplicate = client.post(
        "/api/import", json={"csv": SAMPLE + SAMPLE.splitlines()[-1]}
    )
    observe(
        {
            "unique decisions": len({r["id"] for r in saved["decisions"]}),
            "duplicate HTTP": duplicate.status_code,
        },
        {"unique decisions": 7, "duplicate HTTP": 422},
    )


def test_tc02(client, example, observe):
    """TC-2 | FUNC.2 | Boundary | Vary Ladies’ rooms from zero through one to two; two beds each."""
    counts = []
    for rooms in [0, 1, 2]:
        example["capacity"]["ladies"]["rooms"] = rooms
        rows = run(client, example)["decisions"]
        counts.append(sum(r["hall"] == "ladies" and r["bed"] is not None for r in rows))
    observe(counts, [0, 2, 3])


def test_tc03(client, example, observe):
    """TC-3 | FUNC.3 | Protected claim | Try to override SYN-001 in retained G001-01."""
    saved = run(client, example)
    invalid = change(client, saved, source="SYN-001")
    row = next(
        r
        for r in client.get("/api/runs/" + saved["id"]).json()["decisions"]
        if r["id"] == "SYN-001"
    )
    observe(
        [invalid.status_code, row["status"], row["bed"]], [422, "retained", "G001-01"]
    )


def test_tc04(client, example, observe):
    """TC-4 | FUNC.4 | Boundary | Withhold G001-02; all other example slots usable."""
    example["capacity"]["gents"]["unavailable"] = ["G001-02"]
    rows = run(client, example)["decisions"]
    beds = [r["bed"] for r in rows if r["bed"]]
    observe(
        {"claimed": sorted(beds), "duplicate claims": len(beds) - len(set(beds))},
        {"claimed": ["G001-01", "L001-01", "L001-02"], "duplicate claims": 0},
    )


def test_tc05(client, example, observe):
    """TC-5 | FUNC.5 | Priority classes | Compete for three vacancies; SYN-005 matches two tiers."""
    rows = run(client, example)["decisions"]
    observe(
        {r["id"]: r["tier"] for r in rows if r["status"] == "offered"},
        {"SYN-002": "government", "SYN-005": "government", "SYN-006": "disability"},
    )


def test_tc06(client, example, observe):
    """TC-6 | FUNC.6 | Metamorphic | Set all categories to private; reverse input order at seed 17."""
    for p in example["applicants"]:
        p["categories"] = ["private"]
    first = run(client, example)["decisions"]
    example["applicants"].reverse()
    second = run(client, example)["decisions"]
    observe(
        {"identical full registers": first == second, "rows": len(second)},
        {"identical full registers": True, "rows": 7},
    )


def test_tc07(client, example, observe):
    """TC-7 | FUNC.7 | Outcome classes | Clear SYN-007 categories; read the persisted audit."""
    example["applicants"][-1]["categories"] = []
    saved = run(client, example)
    rows = client.get("/api/runs/" + saved["id"]).json()["decisions"]
    observe(
        {
            "explained": sum(bool(r["basis"].strip()) for r in rows),
            "states": dict(Counter(r["status"] for r in rows)),
        },
        {
            "explained": 7,
            "states": {"review": 1, "retained": 1, "offered": 3, "waitlisted": 2},
        },
    )


def test_tc08(client, example, observe):
    """TC-8 | FUNC.8 | Invalid class | Submit a whitespace-only override reason."""
    saved = run(client, example)
    res = change(client, saved, reason="   ")
    observed = client.get("/api/runs/" + saved["id"]).json()
    observe([res.status_code, observed == saved], [422, True])


def test_tc09(client, example, observe):
    """TC-9 | FUNC.9 | State transition | Replace SYN-002 with SYN-004; retry stale revision."""
    saved = run(client, example)
    updated = change(client, saved).json()
    retry = change(client, saved)
    events = client.get("/api/runs/" + saved["id"]).json()["events"]
    (entry,) = events
    observe(
        [
            updated["revision"],
            retry.status_code,
            entry["reason"],
            [(r["id"], r["status"]) for r in entry["before"]],
            [(r["id"], r["status"]) for r in entry["after"]],
        ],
        [
            1,
            409,
            "Synthetic reassignment",
            [("SYN-002", "offered"), ("SYN-004", "waitlisted")],
            [("SYN-002", "waitlisted"), ("SYN-004", "offered")],
        ],
    )


def test_tc10(client, example, observe):
    """TC-10 | FUNC.10 | Provenance classes | Read channels for all four example placements."""
    rows = run(client, example)["decisions"]
    observe(
        {r["id"]: r["channel"] for r in rows if r["bed"]},
        {
            "SYN-001": "custodian",
            "SYN-002": "guild",
            "SYN-005": "custodian",
            "SYN-006": "unknown",
        },
    )


def test_tc11(client, example, observe):
    """TC-11 | FUNC.11 | Attachment without a claim | Import SYN-004 attached to Gents’; preserve its attachment with zero assigned beds."""
    lines = SAMPLE.splitlines()
    text = "\n".join(
        [
            lines[0] + ",attachment_hall",
            *[row + (",gents" if "SYN-004," in row else ",") for row in lines[1:]],
        ]
    )
    res = client.post("/api/import", json={"csv": text})
    actual = {"import HTTP": res.status_code}
    if res.is_success:
        saved = run(client, {**example, "applicants": res.json()})
        applicant = next(
            p for p in saved["scenario"]["applicants"] if p["id"] == "SYN-004"
        )
        decision = next(r for r in saved["decisions"] if r["id"] == "SYN-004")
        actual.update(
            attachment=applicant.get("attachment_hall"),
            status=decision["status"],
            bed=decision["bed"],
        )
    observe(
        actual,
        {
            "import HTTP": 200,
            "attachment": "gents",
            "status": "waitlisted",
            "bed": None,
        },
    )


def test_tc12(client, example, observe):
    """TC-12 | FUNC.12 | State transition | Confirm forfeiture by SYN-002 with two waitlisted Gents’ applicants."""
    saved = run(client, example)
    rows = change(
        client,
        saved,
        action="forfeit",
        target=None,
        reason="Synthetic confirmed release",
    ).json()["decisions"]
    observe(
        {
            r["id"]: [r["status"], r["bed"]]
            for r in rows
            if r["id"] in {"SYN-002", "SYN-003"}
        },
        {"SYN-002": ["forfeited", None], "SYN-003": ["offered", "G001-02"]},
    )


def test_tc14(tmp_path, example, observe):
    """TC-14 | SEC.1 | Role classes | Reviewer attempts to read and override a custodian run."""
    with TestClient(
        make_app(
            f"sqlite:///{tmp_path}/roles.db",
            operator_key="test-op",
            reviewer_key="test-read",
        )
    ) as c:
        c.headers["Authorization"] = "Bearer test-op"
        saved = run(c, example)
        c.headers["Authorization"] = "Bearer test-read"
        forbidden = change(c, saved)
        res = c.get("/api/runs/" + saved["id"])
        observe(
            [res.status_code, forbidden.status_code, res.json() == saved],
            [403, 403, False],
        )


def test_tc15(client, observe):
    """TC-15 | LEG.1 | Input classes | Inspect the generated demo list and submit an invalid provenance label."""
    import re

    rows = client.get("/api/example").json()
    rejected = client.post(
        "/api/import", json={"csv": SAMPLE.replace("SYNTHETIC", "UNLABELLED", 1)}
    )
    observe(
        [
            rows["label"],
            all(re.fullmatch(r"SYN-[0-9]{3}", p["id"]) for p in rows["applicants"]),
            rejected.status_code,
        ],
        ["SYNTHETIC", True, 422],
    )


@pytest.mark.parametrize(
    "csv_text",
    [
        "id,hall\nSYN-004,gents",
        SAMPLE.splitlines()[0],
        SAMPLE.replace(
            "SYN-004,gents,private,custodian,", "SYN-004,gents,private,custodian"
        ),
        SAMPLE.replace("SYN-004", "invalid ID"),
        SAMPLE.splitlines()[0] + '\n"unfinished quote',
        SAMPLE.splitlines()[0]
        + ",attachment_hall\n"
        + SAMPLE.splitlines()[1]
        + ",other",
    ],
)
def test_import_rejects_invalid_files(client, csv_text):
    response = client.post("/api/import", json={"csv": csv_text})
    assert response.status_code == 422
    assert response.json()["detail"]


def test_empty_room_limit_and_bad_inventory(client, example):
    settings = example["capacity"]["ladies"]
    for invalid in (-1, 1000):
        settings["rooms"] = invalid
        assert client.post("/api/runs", json=example).status_code == 422
    settings.update(rooms=1, unavailable=["L002-01"])
    assert client.post("/api/runs", json=example).status_code == 422
