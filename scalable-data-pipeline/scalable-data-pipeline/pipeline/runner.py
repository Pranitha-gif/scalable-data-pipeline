"""Orchestration: parallel transform workers + single writer, with retries."""
import logging
import os
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

from .config import Config
from .extract import list_files, read_chunks
from .load import connect, upsert
from .transform import transform_chunk

log = logging.getLogger("pipeline")


@dataclass
class Stats:
    files: int = 0
    chunks: int = 0
    loaded: int = 0
    rejected: int = 0
    seconds: float = 0.0


def _with_retries(fn, retries: int, backoff: float):
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            if attempt == retries:
                raise
            wait = backoff * 2 ** (attempt - 1)
            log.warning("attempt %d failed (%s); retrying in %.1fs", attempt, exc, wait)
            time.sleep(wait)


def run(cfg: Config) -> Stats:
    start = time.time()
    stats = Stats()
    os.makedirs(os.path.dirname(cfg.db_path) or ".", exist_ok=True)
    conn = connect(cfg.db_path)
    files = list_files(cfg.input_dir)
    stats.files = len(files)

    with ProcessPoolExecutor(max_workers=cfg.workers) as pool:
        for path in files:
            log.info("processing %s", path)
            # Submit chunks as they are read (bounded by chunk_size per task).
            futures = [
                pool.submit(transform_chunk, chunk, cfg.required_columns)
                for chunk in read_chunks(path, cfg.chunk_size)
            ]
            for fut in futures:  # preserve order; writer stays single-threaded
                clean, rejected = fut.result()
                stats.chunks += 1
                stats.rejected += rejected
                if clean:
                    stats.loaded += _with_retries(
                        lambda c=clean: upsert(conn, c),
                        cfg.max_retries,
                        cfg.retry_backoff_seconds,
                    )
    conn.close()
    stats.seconds = round(time.time() - start, 2)
    return stats
