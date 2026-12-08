from fastapi.testclient import TestClient

from hallmatch.web import make_app


def test_operator_workflow_and_persistence(tmp_path):
    url = f"sqlite:///{tmp_path}/demo.db"
    with TestClient(
        make_app(url, operator_key="test-op"),
        headers={"Authorization": "Bearer test-op"},
    ) as client:
        assert client.get("/").status_code == 200
        s = client.get("/api/example").json()
        csv = client.get("/api/template").text
        s["applicants"] = client.post("/api/import", json={"csv": csv}).json()
        assert (
            client.post(
                "/api/import", json={"csv": csv.replace("SYNTHETIC", "FIELD")}
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/import", json={"csv": csv + csv.splitlines()[-1]}
            ).status_code
            == 422
        )
        run = client.post("/api/runs", json=s)
        assert run.status_code == 201
        path = "/api/runs/" + run.json()["id"]
        change = {
            "revision": 0,
            "action": "override",
            "source": "SYN-002",
            "target": "SYN-004",
            "reason": " ",
        }
        assert client.post(path + "/changes", json=change).status_code == 422
        change["reason"] = "Synthetic review example"
        assert (
            client.post(
                path + "/changes", json={**change, "target": "SYN-007"}
            ).status_code
            == 422
        )
        first = client.post(path + "/changes", json=change)
        assert first.status_code == 200
        e = first.json()["events"][0]
        assert [r["status"] for r in e["before"]] == ["offered", "waitlisted"]
        assert [r["status"] for r in e["after"]] == ["waitlisted", "offered"]
        assert e["after"][1]["channel"] == "manual"
        assert client.post(path + "/changes", json=change).status_code == 409
        second = client.post(
            path + "/changes",
            json={
                "revision": 1,
                "action": "forfeit",
                "source": "SYN-004",
                "reason": "Synthetic confirmed release",
            },
        )
        assert second.status_code == 200
        assert second.json()["events"][1]["after"][1]["id"] == "SYN-002"
    with TestClient(
        make_app(url, operator_key="test-op"),
        headers={"Authorization": "Bearer test-op"},
    ) as client:
        assert client.get(path).json() == second.json()


def test_reviewer_access(tmp_path, example):
    app = make_app(
        f"sqlite:///{tmp_path}/roles.db",
        operator_key="test-op",
        reviewer_key="test-review",
    )
    with TestClient(app) as client:
        assert client.post("/api/runs", json=example).status_code == 401
        op = {"Authorization": "Bearer test-op"}
        reviewer = {"Authorization": "Bearer test-review"}
        run = client.post("/api/runs", json=example, headers=op).json()
        path = "/api/runs/" + run["id"]
        assert client.get(path, headers=reviewer).status_code == 403
        assert (
            client.post(
                path + "/changes",
                headers=reviewer,
                json={
                    "revision": 0,
                    "action": "forfeit",
                    "source": "SYN-002",
                    "reason": "test",
                },
            ).status_code
            == 403
        )


def test_two_operators_cannot_consume_one_revision(tmp_path, example):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    app = make_app(f"sqlite:///{tmp_path}/concurrent.db", operator_key="test-op")
    with TestClient(app, headers={"Authorization": "Bearer test-op"}) as client:
        run = client.post("/api/runs", json=example).json()
        path = "/api/runs/" + run["id"]
        barrier = Barrier(2)

        def change(target):
            barrier.wait(timeout=5)
            return client.post(
                path + "/changes",
                json={
                    "revision": 0,
                    "action": "override",
                    "source": "SYN-002",
                    "target": target,
                    "reason": "Concurrent synthetic review",
                },
            ).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(change, ["SYN-003", "SYN-004"])) == [200, 409]
        updated = client.get(path).json()
        assert updated["revision"] == len(updated["events"]) == 1
