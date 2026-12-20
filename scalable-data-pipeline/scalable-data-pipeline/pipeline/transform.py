"""Transform: validate, clean and type-cast a chunk of rows."""
from datetime import datetime
from typing import Dict, List, Tuple


def transform_chunk(
    rows: List[Dict[str, str]], required: List[str]
) -> Tuple[List[Tuple], int]:
    """Return (clean_rows, rejected_count). Pure function -> safe to parallelise."""
    clean, rejected = [], 0
    for row in rows:
        try:
            if any(not (row.get(c) or "").strip() for c in required):
                raise ValueError("missing required value")
            record = (
                int(row["id"]),
                row["name"].strip().title(),
                round(float(row["amount"]), 2),
                datetime.strptime(row["date"].strip(), "%Y-%m-%d").date().isoformat(),
            )
            clean.append(record)
        except (ValueError, KeyError, TypeError):
            rejected += 1
    return clean, rejected
