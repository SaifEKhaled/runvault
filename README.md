# RunVault

RunVault records what a batch job actually ran, so a result can still be
explained or repeated after the job script has changed and scratch has been
purged. It is written for SLURM clusters where the compute nodes have no
internet access.

It goes in the job script, in front of the command you already use:

```bash
#!/bin/bash
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=32
#SBATCH --time=02:00:00

runvault run -- mpirun ./wave_solver params.prm
```

> Early development. The API can store and return runs. The `run`, `sync`,
> `trace` and `compare` commands are not implemented yet, this page describes
> what is being built.

## What gets recorded

For each run: the git commit, the command line and parameters, the environment,
the SLURM job details, start and end time, exit status, and a hash of every
output file. A job that crashes or is killed still leaves a record, marked as
failed or incomplete.

Records go to a folder on the shared filesystem, so recording never depends on
the network. Uploading is a separate step, done from the login node:

```bash
runvault sync
```

An interrupted sync can be run again without creating duplicates. Files are
checked against their hash on arrival.

Later, starting from a plot or a solution file:

```bash
runvault trace wave_t040.png     # which run made this file?
runvault compare 41 57           # what changed between these two?
```

## Architecture

![Compute nodes write to the shared filesystem, the login node syncs records to the API and files to MinIO](docs/architecture.svg)

The API is written in FastAPI and keeps the run records in PostgreSQL. Output
files go to MinIO through boto3, so another S3-compatible store can take its
place.

## Development

Python 3.11 or newer.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ruff check . && ruff format --check .
pytest
```

The tests start a temporary PostgreSQL, so Docker has to be running.

Later, the full system will be tested on a small SLURM cluster in Docker whose compute
containers cannot reach the API, using an MPI finite element solver as the
workload. The main scenario submits 20 jobs, kills one partway, cuts the
connection during the sync, and expects exactly 20 runs on the server with
every hash matching.

The API needs the `server` extra (included in `dev`) and reads its settings from
the environment:

```bash
export RUNVAULT_DATABASE_URL=postgresql+psycopg://runvault:runvault@localhost:5432/runvault
export RUNVAULT_S3_ENDPOINT_URL=http://localhost:9000
export RUNVAULT_S3_ACCESS_KEY=runvault
export RUNVAULT_S3_SECRET_KEY=runvault-secret
alembic upgrade head
uvicorn --factory runvault.api.app:create_app
```

`GET /health` answers once it is up.

To run the API with PostgreSQL and MinIO in Docker instead:

```bash
docker compose up --build --wait
docker compose exec api alembic upgrade head
curl localhost:8000/health
```

MinIO no longer publishes images, so the first build compiles it from source and
takes a few minutes. The MinIO console is on port 9001.

## License

[MIT](LICENSE)
