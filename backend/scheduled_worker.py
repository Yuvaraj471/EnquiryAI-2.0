import os
import sys
import traceback

from pathlib import Path
from datetime import datetime, timedelta
from contextlib import redirect_stdout, redirect_stderr

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.automation_worker import prepare_due_followups

LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "automation.log"
LOCK_FILE = PROJECT_ROOT / "automation.lock"
LOCK_TIMEOUT_MINUTES = 30


def acquire_lock():
    """Create an exclusive lock so manual and scheduled runs cannot overlap."""
    if LOCK_FILE.exists():
        try:
            lock_age = datetime.now() - datetime.fromtimestamp(
                LOCK_FILE.stat().st_mtime
            )

            if lock_age <= timedelta(minutes=LOCK_TIMEOUT_MINUTES):
                return False

            # Treat a lock older than the timeout as stale.
            LOCK_FILE.unlink(missing_ok=True)

        except OSError:
            return False

    try:
        with LOCK_FILE.open("x", encoding="utf-8") as lock:
            lock.write(f"PID: {os.getpid()}\n")
            lock.write(f"Started: {datetime.now().isoformat()}\n")
        return True

    except FileExistsError:
        # Another worker acquired the lock at the same time.
        return False
    except OSError:
        return False


def run_scheduled_automation():
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    if not acquire_lock():
        print(
            "Automation was not started because another execution "
            "is running or a lock could not be acquired."
        )
        return False

    success = False

    try:
        with LOG_FILE.open("a", encoding="utf-8") as log:
            with redirect_stdout(log), redirect_stderr(log):
                print("\n" + "=" * 60)
                print("ENQUIRYAI SCHEDULED AUTOMATION")
                print("Execution Time:", datetime.now())
                print("=" * 60)

                try:
                    drafts = prepare_due_followups()
                    print("\nAUTOMATION RESULT")
                    print("-" * 40)
                    print("Execution Status: SUCCESS")
                    print("New Drafts Generated:", len(drafts))
                    success = True

                except Exception as error:
                    print("\nAUTOMATION RESULT")
                    print("-" * 40)
                    print("Execution Status: FAILED")
                    print("Error:", error)
                    traceback.print_exc()

                finally:
                    print("\nExecution Finished:", datetime.now())
                    print("=" * 60)

    except Exception as logging_error:
        print(f"Could not write automation log: {logging_error}")
        success = False

    finally:
        try:
            LOCK_FILE.unlink(missing_ok=True)
        except OSError as lock_error:
            print(f"Warning: could not remove automation lock: {lock_error}")

    return success


if __name__ == "__main__":
    if not run_scheduled_automation():
        sys.exit(1)
