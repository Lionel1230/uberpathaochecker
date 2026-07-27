"""Thread-safe job store for upload + analysis progress tracking."""

from __future__ import annotations

import threading
import uuid
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class JobStatus(str, Enum):
    UPLOADING = "uploading"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Job:
    id: str
    status: JobStatus = JobStatus.UPLOADING
    upload_progress: int = 0
    analyze_progress: int = 0
    total_files: int = 0
    analyzed_count: int = 0
    results: list[dict[str, Any]] = field(default_factory=list)
    error: str = ""
    upload_dir: Path | None = None


class JobStore:
    """In-memory job registry guarded by a lock."""

    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._lock = threading.Lock()

    def create(self, upload_dir: Path | None = None) -> Job:
        job_id = uuid.uuid4().hex
        job = Job(id=job_id, upload_dir=upload_dir)
        with self._lock:
            self._jobs[job_id] = job
        return job

    def get(self, job_id: str) -> Job | None:
        with self._lock:
            return self._jobs.get(job_id)

    def update(self, job_id: str, **kwargs: Any) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job:
                for key, value in kwargs.items():
                    setattr(job, key, value)

    def to_dict(self, job: Job) -> dict[str, Any]:
        return {
            "id": job.id,
            "status": job.status.value,
            "upload_progress": job.upload_progress,
            "analyze_progress": job.analyze_progress,
            "total_files": job.total_files,
            "analyzed_count": job.analyzed_count,
            "results": job.results,
            "error": job.error,
        }

    def cleanup(self, job_id: str) -> None:
        with self._lock:
            self._jobs.pop(job_id, None)


job_store = JobStore()
