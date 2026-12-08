"""Copy synthetic residence charges to a finance-owned staging table."""

import argparse
import os
from pathlib import Path

from sqlalchemy import MetaData, create_engine, insert, select
from sqlalchemy.exc import IntegrityError

from hallmatch.finance import charges

inbox = charges.to_metadata(MetaData(), name="hallmatch_portal_fee_import")


def sync(source, destination):
    inserted = 0
    with source.connect() as reader:
        for charge in reader.execute(select(charges)).mappings():
            if not charge["student"].startswith("SYN-"):
                raise ValueError("This connector processes synthetic accounts only.")
            try:
                with destination.begin() as writer:
                    writer.execute(insert(inbox).values(**charge))
                inserted += 1
            except IntegrityError:
                with destination.connect() as conn:
                    existing = (
                        conn.execute(
                            select(inbox).where(
                                inbox.c.reference == charge["reference"]
                            )
                        )
                        .mappings()
                        .one_or_none()
                    )
                    if not existing or dict(existing) != dict(charge):
                        raise ValueError(
                            "Finance staging entry needs reconciliation."
                        ) from None
    return inserted


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Create and use an isolated SQLite finance staging database.",
    )
    args = parser.parse_args()
    private = Path("data/private")
    source = create_engine(
        os.getenv(
            "HALLMATCH_DATABASE_URL", f"sqlite:///{private}/hallmatch-demo.sqlite3"
        )
    )
    if args.demo:
        private.mkdir(parents=True, exist_ok=True)
        destination = create_engine(f"sqlite:///{private}/demo-portal.sqlite3")
        inbox.create(destination, checkfirst=True)
    else:
        destination = create_engine(os.environ["HALLMATCH_FINANCE_STAGING_URL"])
    print(f"{sync(source, destination)} synthetic fee entries delivered to staging.")
