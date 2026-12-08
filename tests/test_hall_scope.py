from fastapi.testclient import TestClient

from hallmatch.web import make_app


def test_scoped_desks_migrate_independently(tmp_path):
    url = f"sqlite:///{tmp_path}/legacy.db"
    api = "/api/housing"
    path = api + "/term"
    stock = {"rooms": 1, "beds_per_room": 1}
    auth = {"Authorization": "Bearer staff"}
    with TestClient(
        make_app(url, hall=None, operator_key="staff"), headers=auth
    ) as old:
        old.post(
            api,
            json={
                "cycle": "term",
                "seed": 17,
                "capacity": dict.fromkeys(("ladies", "gents"), stock),
            },
        ).raise_for_status()
        for hall in ("gents", "ladies"):
            person = {
                "id": "SYN-" + hall.upper(),
                "hall": hall,
                "sponsorship": "private",
                "access_needs": False,
                "channel": "custodian",
            }
            old.post(path + "/applications", json=person).raise_for_status()
    with (
        TestClient(make_app(url, operator_key="staff"), headers=auth) as boys,
        TestClient(
            make_app(url, hall="ladies", operator_key="staff"), headers=auth
        ) as girls,
    ):
        assert boys.get("/api/desk-profile").json()["hall"] == "gents"
        assert "ladies" not in boys.get("/api/desk-template").text
        data = boys.get(path).json()
        assert set(data["capacity"]) == {"gents"} and "SYN-LADIES" not in str(data)
        assert boys.get(path + "/mine").status_code == 404
        rev = {"X-Desk-Revision": str(data["revision"])}
        assert (
            boys.put(
                path + "/capacity", headers=rev, json={"capacity": {"ladies": stock}}
            ).status_code
            == 422
        )
        assert boys.post(path + "/applications", json=person).status_code == 422
        assert (
            boys.post(
                path + "/import",
                headers=rev,
                json={"csv": girls.get("/api/desk-template").text},
            ).status_code
            == 422
        )
        boys.post(path + "/publish", headers=rev).raise_for_status()
        assert not girls.get(path).json()["published"]
        assert girls.get(path).json()["decisions"] == []
    with TestClient(make_app(url, operator_key="staff"), headers=auth) as reopened:
        assert reopened.get(path).json()["decisions"][0]["status"] == "offered"
