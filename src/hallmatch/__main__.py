"""Read one JSON scenario on stdin and write its allocation report on stdout."""

import json
import sys

from .engine import Scenario, allocate


def main():
    try:
        scenario = Scenario.model_validate_json(sys.stdin.read())
        json.dump(
            {"scenario": scenario.model_dump(), "decisions": allocate(scenario)},
            sys.stdout,
            indent=2,
        )
        print()
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
