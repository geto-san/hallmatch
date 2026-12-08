import csv
import hmac
import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import Field, field_validator
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from .engine import InputModel, Scenario, SyntheticID
from .finance import FEE
from .housing import HALLS, housing_router, migrate_hall
from .imports import parse_csv
from .store import StaleRevision, change_run, create_run, metadata, read_run

ROOT = Path(__file__).resolve().parents[2]
STATIC = Path(__file__).parent / "static"
SAMPLE = ROOT / "data" / "synthetic"


class Upload(InputModel):
    csv: str


class Change(InputModel):
    revision: int = Field(ge=0)
    action: Literal["override", "forfeit"]
    source: SyntheticID
    target: SyntheticID | None = None
    reason: str = Field(max_length=500)

    @field_validator("reason")
    @classmethod
    def check_reason(cls, reason):
        if not reason.strip():
            raise ValueError("Give a reason for the change.")
        return reason.strip()


def make_app(
    database_url=None,
    *,
    operator_key=None,
    reviewer_key=None,
    hall="gents",
    directory_url=None,
):
    if operator_key and operator_key == reviewer_key:
        raise ValueError("Use distinct credentials.")
    if hall is not None and hall not in HALLS:
        raise ValueError("HALLMATCH_HALL must be gents or ladies.")
    db = create_engine(
        database_url or f"sqlite:///{ROOT / 'data/private/hallmatch-demo.sqlite3'}"
    )

    directory = create_engine(directory_url) if directory_url else None

    @asynccontextmanager
    async def lifespan(app):
        if database_url is None:
            (ROOT / "data/private").mkdir(parents=True, exist_ok=True)
        metadata.create_all(db)
        if hall:
            migrate_hall(db, hall)
        try:
            yield
        finally:
            db.dispose()
            if directory is not None:
                directory.dispose()

    api = FastAPI(title="HallMatch synthetic prototype", lifespan=lifespan)

    def role(authorization: str = Header(default="")):
        if not operator_key:
            raise HTTPException(503, "Set the custodian key before using HallMatch.")
        for name, key in (("operator", operator_key), ("reviewer", reviewer_key)):
            if key and hmac.compare_digest(
                authorization.encode(), f"Bearer {key}".encode()
            ):
                return name
        raise HTTPException(401, "Enter a valid access key.")

    def operator(current: Annotated[str, Depends(role)]):
        if current != "operator":
            raise HTTPException(403, "Operator access is required.")

    api.include_router(housing_router(db, operator, hall))

    @api.get("/api/directory/{student}", dependencies=[Depends(operator)])
    def directory_lookup(student: SyntheticID):
        if directory is None:
            with (ROOT / "config/directory-demo.csv").open(newline="") as f:
                row = next(
                    (r for r in csv.DictReader(f) if r["student"] == student), None
                )
            source = "the synthetic directory"
        else:
            try:
                with directory.connect() as conn:
                    row = (
                        conn.execute(
                            text(
                                "SELECT sponsorship, access_needs FROM hallmatch_student_directory WHERE student = :student"
                            ),
                            {"student": student},
                        )
                        .mappings()
                        .one_or_none()
                    )
            except SQLAlchemyError as exc:
                raise HTTPException(
                    503, "The configured directory is unavailable."
                ) from exc
            source = "the configured directory"
        if row is None:
            raise HTTPException(
                404, "No directory match. Check the ID or enter the details manually."
            )
        if row["sponsorship"] not in {"government", "private"} or str(
            row["access_needs"]
        ).lower() not in {"0", "1", "true", "false"}:
            raise HTTPException(422, "Directory details need review.")
        return {
            "sponsorship": row["sponsorship"],
            "access_needs": str(row["access_needs"]).lower() in {"1", "true"},
            "source": source,
        }

    @api.get("/api/desk-profile")
    def profile():
        names = {"gents": "Kihumuro Hall · Boys", "ladies": "Kihumuro Hall · Girls"}
        return {"fee": FEE, "hall": hall, "name": names.get(hall, "Kihumuro halls")}

    @api.get("/api/desk-template")
    def desk_template():
        import csv
        import io

        with (SAMPLE / "applicants.csv").open(newline="") as source:
            reader = csv.DictReader(source)
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=reader.fieldnames)
            writer.writeheader()
            writer.writerows(r for r in reader if not hall or r["hall"] == hall)
        return Response(
            output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=hall-applicants.csv"},
        )

    @api.get("/")
    def home(run: str | None = None):
        return FileResponse(STATIC / ("index.html" if run else "housing.html"))

    @api.get("/register")
    def register():
        return FileResponse(STATIC / "index.html")

    @api.get("/api/example")
    def example():
        settings = json.loads((SAMPLE / "settings.json").read_text())
        return {
            **settings,
            "applicants": parse_csv((SAMPLE / "applicants.csv").read_text()),
        }

    @api.get("/api/template")
    def template():
        return FileResponse(
            SAMPLE / "applicants.csv", filename="synthetic-applicants.csv"
        )

    @api.post("/api/import", dependencies=[Depends(operator)])
    def upload(payload: Upload):
        try:
            return parse_csv(payload.csv)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @api.post("/api/runs", status_code=201, dependencies=[Depends(operator)])
    def run(scenario: Scenario):
        return create_run(db, scenario)

    @api.get("/api/runs/{run_id}", dependencies=[Depends(operator)])
    def audit(run_id: str):
        with db.connect() as conn:
            try:
                return read_run(conn, run_id)
            except KeyError:
                raise HTTPException(404, "Run not found.") from None

    @api.post("/api/runs/{run_id}/changes", dependencies=[Depends(operator)])
    def modify(run_id: str, change: Change):
        try:
            return change_run(db, run_id, change)
        except KeyError:
            raise HTTPException(404, "Run not found.") from None
        except StaleRevision:
            raise HTTPException(
                409, "The register changed. Reload this run and review it again."
            ) from None
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    api.mount("/static", StaticFiles(directory=STATIC), name="static")
    return api


app = make_app(
    os.getenv("HALLMATCH_DATABASE_URL"),
    operator_key=os.getenv("HALLMATCH_OPERATOR_KEY"),
    reviewer_key=os.getenv("HALLMATCH_REVIEWER_KEY"),
    directory_url=os.getenv("HALLMATCH_DIRECTORY_URL"),
    hall=os.getenv("HALLMATCH_HALL", "gents"),
)
