import uuid
from datetime import UTC, datetime

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from runvault.api.models import Artifact, Metric, Project, Run, RunStatus

SHA = "ab" * 32


@pytest.fixture
def session(app, clean_db):
    with Session(app.state.engine) as session:
        yield session


@pytest.fixture
def project():
    return Project(name="wave-solver")


def make_run(project, **fields):
    return Run(
        id=uuid.uuid4(),
        project=project,
        status=RunStatus.COMPLETED,
        command=["./solver"],
        started_at=datetime.now(UTC),
        **fields,
    )


def file(**fields):
    return Artifact(**{"path": "wave.png", "size": 10, "sha256": SHA} | fields)


def test_run_with_files_and_metrics(session, project):
    run = make_run(
        project,
        artifacts=[Artifact(path="out/solution.h5", size=5 * 1024**3, sha256=SHA)],
        metrics=[
            Metric(name="l2_error", value=3.2e-5),
            Metric(name="residual", step=1, value=0.1),
            Metric(name="residual", step=2, value=0.01),
        ],
    )
    session.add(run)
    session.commit()

    assert run.artifacts[0].size == 5 * 1024**3
    assert {(m.name, m.step): m.value for m in run.metrics} == {
        ("l2_error", None): 3.2e-5,
        ("residual", 1): 0.1,
        ("residual", 2): 0.01,
    }


def test_two_runs_can_have_the_same_file(session, project):
    for _ in range(2):
        session.add(make_run(project, artifacts=[file()]))
    session.commit()


@pytest.mark.parametrize(
    ("children", "constraint"),
    [
        ({"artifacts": [file(), file()]}, "uq_artifacts_run_id"),
        ({"artifacts": [file(size=-1)]}, "ck_artifacts_size"),
        ({"artifacts": [file(sha256=SHA.upper())]}, "ck_artifacts_sha256"),
        ({"artifacts": [file(sha256="abc")]}, "ck_artifacts_sha256"),
        ({"metrics": [Metric(name="l2", value=1.0) for _ in range(2)]}, "uq_metrics_run_id"),
        (
            {"metrics": [Metric(name="l2", step=1, value=1.0) for _ in range(2)]},
            "uq_metrics_run_id",
        ),
    ],
    ids=["same path", "negative size", "uppercase hash", "short hash", "same metric", "same step"],
)
def test_bad_rows_are_rejected(session, project, children, constraint):
    session.add(make_run(project, **children))
    with pytest.raises(IntegrityError) as err:
        session.commit()
    assert err.value.orig.diag.constraint_name == constraint
