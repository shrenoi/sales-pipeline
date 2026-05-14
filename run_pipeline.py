import sys
import time
from loguru import logger

from etl.ingest import ingest
from etl.transform import transform
from etl.load import load
from dq.checks import run_checks
from ml.forecast import train


def run_pipeline():
    logger.info("=" * 50)
    logger.info("  SALES INTELLIGENCE PIPELINE — START")
    logger.info("=" * 50)

    steps = [
        ("Ingest",     ingest),
        ("Transform",  transform),
        ("Load",       load),
        ("DQ Checks",  run_checks),
        ("ML Forecast",train),
    ]

    results = {}
    total_start = time.time()

    for name, fn in steps:
        logger.info(f"\n── Step: {name} ──")
        start = time.time()
        try:
            output = fn()
            elapsed = time.time() - start
            results[name] = ("PASS", elapsed)
            logger.success(f"{name} completed in {elapsed:.2f}s")
        except Exception as e:
            elapsed = time.time() - start
            results[name] = ("FAIL", elapsed)
            logger.error(f"{name} FAILED: {e}")
            logger.error("Pipeline aborted.")
            sys.exit(1)

    total = time.time() - total_start

    logger.info("\n" + "=" * 50)
    logger.info("  PIPELINE SUMMARY")
    logger.info("=" * 50)
    for name, (status, elapsed) in results.items():
        logger.info(f"  {status}  {name:<15} {elapsed:.2f}s")
    logger.info(f"\n  Total time: {total:.2f}s")
    logger.success("Pipeline complete. Run: streamlit run dashboard/app.py")


if __name__ == "__main__":
    run_pipeline()