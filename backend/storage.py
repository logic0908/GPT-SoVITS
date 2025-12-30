from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Dict, Optional


class TaskState(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    DONE = "done"
    FAILED = "failed"


@dataclass
class TaskRecord:
    task_id: str
    state: TaskState = TaskState.PENDING
    message: str = "Queued"
    result_path: Optional[Path] = None
    metadata: Dict[str, str] = field(default_factory=dict)


class TaskStore:
    def __init__(self) -> None:
        self._tasks: Dict[str, TaskRecord] = {}

    def create(self, task_id: str) -> TaskRecord:
        record = TaskRecord(task_id=task_id)
        self._tasks[task_id] = record
        return record

    def get(self, task_id: str) -> Optional[TaskRecord]:
        return self._tasks.get(task_id)

    def update(
        self,
        task_id: str,
        *,
        state: TaskState,
        message: str | None = None,
        result_path: Optional[Path] = None,
    ) -> None:
        record = self._tasks[task_id]
        record.state = state
        if message is not None:
            record.message = message
        if result_path is not None:
            record.result_path = result_path
