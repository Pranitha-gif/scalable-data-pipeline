"""Extract: stream CSV files in fixed-size chunks (constant memory)."""
import csv
import glob
import os
from typing import Dict, Iterator, List


def list_files(input_dir: str) -> List[str]:
    return sorted(glob.glob(os.path.join(input_dir, "*.csv")))


def read_chunks(path: str, chunk_size: int) -> Iterator[List[Dict[str, str]]]:
    """Yield lists of row dicts, never loading the whole file at once."""
    with open(path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        chunk: List[Dict[str, str]] = []
        for row in reader:
            chunk.append(row)
            if len(chunk) >= chunk_size:
                yield chunk
                chunk = []
        if chunk:
            yield chunk
