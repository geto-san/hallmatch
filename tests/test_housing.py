import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from hallmatch.web import make_app

BASE = "/api/housing"
PATH = BASE + "/term"
OP = {"Authorization": "Bearer operator"}


@pytest.fixture
def desk(tmp_path):
    url = f"sqlite:///{tmp_path}/hall.db"
    with TestClient(
        make_app(url, operator_key="operator", reviewer_key="review"), headers=OP
    ) as c:
        c.post(
            BASE,
            json={
                "cycle": "term",
                "capacity": {"gents": {"rooms": 1, "beds_per_room": 1}},
                "seed": 17,
            },
        ).raise_for_status()
        yield c


def version(c):
    return {"X-Desk-Revision": str(c.get(PATH).json()["revision"])}


def act(c, action, student, **extra):
    return c.post(
        PATH + "/actions",
        headers=version(c),
        json={
            "action": action,
            "id": student,
            "reason": "Synthetic registration",
            **extra,
        },
    )


def record(c, id, sponsor="private", source="manual"):
    return c.post(
        PATH + "/applications",
        json={
            "id": id,
            "sponsorship": sponsor,
            "source": source,
            "hall": "gents",
            "access_needs": False,
        },
    )


def test_registration_and_backfill(desk):
    c = desk
    record(c, "SYN-A", source="email").raise_for_status()
    record(c, "SYN-B", "government").raise_for_status()
    assert record(c, "SYN-A").status_code == 409
    snap = c.get(PATH).json()
    assert snap["charges"] == [] and snap["events"][0]["source"] == "email"
    assert snap["proposals"][0]["id"] == "SYN-B"
    assert act(c, "check-in", "SYN-B").status_code == 409
    c.post(PATH + "/publish", headers=version(c)).raise_for_status()
    assert c.get(PATH).json()["charges"] == []
    assert act(c, "check-in", "SYN-A").status_code == 409
    act(c, "override", "SYN-B", target="SYN-A").raise_for_status()
    act(c, "check-in", "SYN-A").raise_for_status()
    assert act(c, "check-in", "SYN-A").status_code == 409
    act(c, "check-out", "SYN-A").raise_for_status()
    snap = c.get(PATH).json()
    assert [(f["student"], f["currency"], f["amount"]) for f in snap["charges"]] == [
        ("SYN-A", "UGX", 350000)
    ]
    assert (
        snap["decisions"][0]["id"] == "SYN-B"
        and snap["decisions"][0]["status"] == "offered"
    )


def test_bulk_and_continuing_stay(desk):
    c = desk
    stock = {"gents": {"rooms": 1, "beds_per_room": 2}}
    c.put(
        PATH + "/capacity", headers=version(c), json={"capacity": stock}
    ).raise_for_status()
    csv = c.get("/api/desk-template").text
    result = c.post(PATH + "/import", headers=version(c), json={"csv": csv})
    assert result.json() == {"count": 4}
    assert (
        c.post(PATH + "/import", headers=version(c), json={"csv": csv}).status_code
        == 422
    )
    c.post(PATH + "/publish", headers=version(c)).raise_for_status()
    assert c.get(PATH).json()["charges"] == []
    act(c, "check-in", "SYN-001").raise_for_status()
    while row := next(
        (r for r in c.get(PATH).json()["decisions"] if r["status"] == "offered"), None
    ):
        act(c, "forfeit", row["id"]).raise_for_status()
    c.post(PATH + "/close", headers=version(c)).raise_for_status()
    c.post(
        BASE, json={"cycle": "next", "capacity": stock, "seed": 17}
    ).raise_for_status()
    new = c.get(BASE + "/next").json()
    assert len(new["charges"]) == 1 and new["charges"][0]["cycle"] == "term"
    assert new["proposals"][0]["bed"] == "G001-01"


def test_custodian_only(tmp_path):
    with TestClient(
        make_app(
            f"sqlite:///{tmp_path}/desk.db",
            operator_key="operator",
            reviewer_key="review",
        )
    ) as c:
        for path in [BASE, PATH, "/api/directory/SYN-001", "/api/runs/test"]:
            assert c.get(path).status_code == 401
            assert (
                c.get(path, headers={"Authorization": "Bearer review"}).status_code
                == 403
            )
        assert record(c, "SYN-A").status_code == 401
        assert (
            c.get(PATH + "/mine", headers={"X-Receipt": "obsolete"}).status_code == 404
        )
        assert c.post(PATH + "/mine/accept").status_code == 404
    with TestClient(make_app(f"sqlite:///{tmp_path}/none.db")) as c:
        assert c.get(BASE).status_code == 503


def test_directory_view(tmp_path):
    url = f"sqlite:///{tmp_path}/university.db"
    with create_engine(url).begin() as conn:
        conn.execute(
            text(
                "CREATE VIEW hallmatch_student_directory AS SELECT 'SYN-A' AS student, 'government' AS sponsorship, 1 AS access_needs"
            )
        )
    with TestClient(
        make_app(
            f"sqlite:///{tmp_path}/desk.db", operator_key="operator", directory_url=url
        ),
        headers=OP,
    ) as c:
        assert c.get("/api/directory/SYN-A").json()["access_needs"] is True
        assert c.get("/api/directory/SYN-Z").status_code == 404


def test_finance_delivery_can_be_retried(desk, tmp_path, monkeypatch):
    import os
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    monkeypatch.setenv("PYTHONPATH", str(root / "src"))
    monkeypatch.setenv("HALLMATCH_DATABASE_URL", f"sqlite:///{tmp_path}/hall.db")
    stage = tmp_path / "data/private/demo-portal.sqlite3"

    def deliver():
        return subprocess.check_output(
            [sys.executable, str(root / "scripts/sync_residence_fees.py"), "--demo"],
            cwd=tmp_path,
            env=os.environ,
            text=True,
        )

    record(desk, "SYN-A").raise_for_status()
    desk.post(PATH + "/publish", headers=version(desk)).raise_for_status()
    assert deliver().startswith("0 ")
    act(desk, "check-in", "SYN-A").raise_for_status()
    assert deliver().startswith("1 ") and deliver().startswith("0 ")
    with create_engine(f"sqlite:///{stage}").connect() as conn:
        assert conn.execute(
            text(
                "SELECT student, currency, SUM(amount) FROM hallmatch_portal_fee_import GROUP BY student, currency"
            )
        ).all() == [("SYN-A", "UGX", 350000)]
