import json
from dataclasses import dataclass, field
from typing import List


@dataclass
class Config:
    input_dir: str = "data/input"
    db_path: str = "data/output/warehouse.db"
    chunk_size: int = 5000
    workers: int = 4
    max_retries: int = 3
    retry_backoff_seconds: float = 0.5
    required_columns: List[str] = field(
        default_factory=lambda: ["id", "name", "amount", "date"]
    )

    @classmethod
    def load(cls, path: str) -> "Config":
        with open(path, "r", encoding="utf-8") as f:
            return cls(**json.load(f))
