import argparse
import logging

from pipeline.config import Config
from pipeline.runner import run


def main():
    p = argparse.ArgumentParser(description="Scalable Data Pipeline")
    p.add_argument("--config", default="config.json")
    p.add_argument("--workers", type=int, help="override worker count")
    args = p.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = Config.load(args.config)
    if args.workers:
        cfg.workers = args.workers
    stats = run(cfg)
    print(
        f"Done: files={stats.files} chunks={stats.chunks} "
        f"loaded={stats.loaded} rejected={stats.rejected} time={stats.seconds}s"
    )


if __name__ == "__main__":
    main()
