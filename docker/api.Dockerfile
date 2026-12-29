FROM python:3.12.16-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir ".[server]"
COPY alembic.ini ./
COPY migrations ./migrations
USER nobody
EXPOSE 8000
CMD ["uvicorn", "--factory", "runvault.api.app:create_app", "--host", "0.0.0.0"]
