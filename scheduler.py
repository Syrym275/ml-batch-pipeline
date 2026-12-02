"""Run the batch prediction job automatically on a schedule (Python scheduler: APScheduler).

Run:  python scheduler.py                       (every 5 minutes, the default)
      INTERVAL_MINUTES=10 python scheduler.py   (every 10 minutes)
Stop with Ctrl+C.

The first run starts immediately, then the job repeats every INTERVAL_MINUTES.
Every run is written to the console and to logs/batch.log.
"""
import logging
import os
from datetime import datetime
from pathlib import Path

from apscheduler.schedulers.blocking import BlockingScheduler

from batch_predict import run_batch

INTERVAL_MINUTES = float(os.environ.get("INTERVAL_MINUTES", 5))
LOG_FILE = Path(__file__).resolve().parent / "logs" / "batch.log"


def job() -> None:
    try:
        run_batch()
    except Exception:  # one failed run must not stop the scheduler
        logging.getLogger("scheduler").exception("Batch run failed - will try again at the next interval.")


def main() -> None:
    LOG_FILE.parent.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(LOG_FILE)],
    )
    scheduler = BlockingScheduler()
    scheduler.add_job(
        job,
        trigger="interval",
        seconds=int(INTERVAL_MINUTES * 60),
        next_run_time=datetime.now(),   # run once right away, then every interval
        max_instances=1,                # never run two batches at the same time
        coalesce=True,                  # if runs were missed, run only once
    )
    logging.getLogger("scheduler").info("Scheduler started: batch job every %s minute(s). Ctrl+C to stop.", INTERVAL_MINUTES)
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logging.getLogger("scheduler").info("Scheduler stopped.")


if __name__ == "__main__":
    main()
