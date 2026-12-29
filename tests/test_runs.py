import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest
from alembic import command
from sqlalchemy import func, select

from runvault.api.models import Project


def make_run(**fields):
    return {
        "id": str(uuid.uuid4()),
        "project": "wave-solver",
        "status": "completed",
        "command": ["mpirun", "-n", "4", "./solver", "params.prm"],
        "started_at": "2026-12-29T14:00:00+01:00",
    } | fields


def count_projects(app):
    with app.state.engine.connect() as connection:
        return connection.scalar(select(func.count()).select_from(Project))


def test_migrations_match_models(alembic_config):
    command.check(alembic_config)


def test_create_and_fetch(client):
    run = make_run(
        params={"dt": 0.001, "theta": 0.5},
        exit_code=0,
        git_commit="9f31c0e",
        environment={"OMP_NUM_THREADS": "1"},
        slurm_job_id="48230_2",
        slurm={"nodes": 2},
        ended_at="2026-12-29T15:36:00+01:00",
    )
    created = client.post("/runs", json=run)
    assert created.status_code == 201

    fetched = client.get(f"/runs/{run['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == created.json()

    body = fetched.json()
    assert body.pop("created_at")
    assert body == run | {
        "started_at": "2026-12-29T13:00:00Z",
        "ended_at": "2026-12-29T14:36:00Z",
    }


def test_running_job_has_no_end(client):
    body = client.post("/runs", json=make_run(status="running")).json()
    assert body["exit_code"] is None
    assert body["ended_at"] is None


def test_duplicate_id_keeps_the_first_run(client, app):
    run = make_run(exit_code=0)
    client.post("/runs", json=run)

    again = client.post("/runs", json=run | {"project": "other", "exit_code": 1})
    assert again.status_code == 409

    body = client.get(f"/runs/{run['id']}").json()
    assert (body["project"], body["exit_code"]) == ("wave-solver", 0)
    assert count_projects(app) == 1


def test_concurrent_runs_share_a_new_project(client, app):
    with ThreadPoolExecutor(8) as pool:
        responses = list(pool.map(lambda _: client.post("/runs", json=make_run()), range(24)))
    assert {r.status_code for r in responses} == {201}
    assert count_projects(app) == 1


def test_unknown_run(client):
    assert client.get(f"/runs/{uuid.uuid4()}").status_code == 404


@pytest.mark.parametrize(
    "fields",
    [
        {"status": "done"},
        {"command": []},
        {"project": ""},
        {"exitcode": 0},
        {"started_at": "2026-12-29T14:00:00"},
    ],
    ids=["status", "empty command", "empty project", "unknown field", "no timezone"],
)
def test_invalid_run_is_rejected(client, fields):
    run = make_run(**fields)
    assert client.post("/runs", json=run).status_code == 422
    assert client.get(f"/runs/{run['id']}").status_code == 404
