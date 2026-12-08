"""White-box checks for the invariant branches that normally receive valid decisions."""

import pytest

from hallmatch.engine import Scenario, allocate, check_allocation


@pytest.mark.parametrize(
    ("fault", "expected"),
    [
        ("duplicate-bed", "Invalid or repeated bed."),
        ("wrong-hall", "Decision hall differs from applicant pool."),
        ("lost-retention", "Decision violates eligibility, retention or status."),
        ("bypassed-tier", "Eligible queue bypassed."),
        ("missing-row", "Incomplete or duplicate decision set."),
    ],
)
def test_invariant_rejects_invalid_register(example, fault, expected):
    scenario = Scenario.model_validate(example)
    decisions = allocate(scenario)
    rows = {row["id"]: row for row in decisions}
    if fault == "duplicate-bed":
        rows["SYN-002"]["bed"] = rows["SYN-001"]["bed"]
    elif fault == "wrong-hall":
        rows["SYN-005"]["hall"] = "gents"
    elif fault == "lost-retention":
        rows["SYN-001"].update(status="waitlisted", bed=None)
    elif fault == "bypassed-tier":
        rows["SYN-003"].update(status="offered", bed=rows["SYN-002"]["bed"])
        rows["SYN-002"].update(status="waitlisted", bed=None)
    else:
        decisions.pop()
    with pytest.raises(ValueError) as error:
        check_allocation(scenario, decisions)
    assert str(error.value) == expected
