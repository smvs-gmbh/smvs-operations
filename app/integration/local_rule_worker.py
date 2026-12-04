"""Local-only rule worker; no import, notification or external service polling."""

import signal
import threading


def main():
    from app.core.db.session import SessionFactory
    from app.domain.exceptions.rule_engine import run_pending

    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    while not stop.is_set():
        try:
            run_pending(SessionFactory, stop=stop)
        except Exception:  # noqa: BLE001 - infrastructure retry without driver/credential output
            print("Local rule pass failed; inspect database readiness.", flush=True)
        stop.wait(15)


if __name__ == "__main__":
    main()
