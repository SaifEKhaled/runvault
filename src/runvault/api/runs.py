import uuid
from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from runvault.api.models import Project, Run
from runvault.api.schemas import RunCreate, RunRead

router = APIRouter(prefix="/runs", tags=["runs"])


def get_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def get_or_create_project(session: Session, name: str) -> Project:
    # two jobs can create the same project at once
    session.execute(insert(Project).values(name=name).on_conflict_do_nothing())
    return session.scalars(select(Project).where(Project.name == name)).one()


@router.post("", status_code=201, response_model=RunRead)
def create_run(body: RunCreate, session: SessionDep):
    project = get_or_create_project(session, body.project)
    run = Run(project=project, **body.model_dump(exclude={"project"}))
    session.add(run)
    try:
        session.commit()
    except IntegrityError:
        raise HTTPException(409, "run already exists") from None
    return run


@router.get("/{run_id}", response_model=RunRead)
def get_run(run_id: uuid.UUID, session: SessionDep):
    run = session.get(Run, run_id)
    if run is None:
        raise HTTPException(404, "run not found")
    return run
