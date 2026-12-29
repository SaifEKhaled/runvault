import uuid
from typing import Any

from pydantic import AliasPath, AwareDatetime, BaseModel, ConfigDict, Field

from runvault.api.models import RunStatus


class RunCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID
    project: str = Field(min_length=1)
    status: RunStatus
    command: list[str] = Field(min_length=1)
    params: dict[str, Any] = {}
    exit_code: int | None = None
    git_commit: str | None = None
    environment: dict[str, Any] = {}
    slurm_job_id: str | None = None
    slurm: dict[str, Any] = {}
    started_at: AwareDatetime
    ended_at: AwareDatetime | None = None


class RunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project: str = Field(validation_alias=AliasPath("project", "name"))
    status: RunStatus
    command: list[str]
    params: dict[str, Any]
    exit_code: int | None
    git_commit: str | None
    environment: dict[str, Any]
    slurm_job_id: str | None
    slurm: dict[str, Any]
    started_at: AwareDatetime
    ended_at: AwareDatetime | None
    created_at: AwareDatetime
