import argparse
import json
import signal
import threading

from sqlalchemy import select

from app.core.db.models import ImportSchedule
from app.core.db.session import SessionFactory
from app.integration.scheduler.handlers import default_handlers, import_backfill
from app.integration.scheduler.heartbeat import worker_heartbeat
from app.integration.scheduler.service import ImportScheduler


def main():
    parser = argparse.ArgumentParser(description="SMVS Operations import scheduler")
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--configure", metavar="IMPORT_KEY")
    actions.add_argument("--run", metavar="IMPORT_KEY")
    actions.add_argument("--tick", action="store_true")
    actions.add_argument("--serve", action="store_true")
    actions.add_argument(
        "--serve-manual",
        action="store_true",
        help="Process explicit queued requests without automatic imports",
    )
    actions.add_argument("--list", action="store_true")
    parser.add_argument("--at", default="04:00")
    parser.add_argument("--every-hours", type=int)
    parser.add_argument("--timezone", default="Europe/Zurich")
    parser.add_argument("--enable", action="store_true")
    args = parser.parse_args()
    scheduler = ImportScheduler(
        SessionFactory, default_handlers(), backfill_handler=import_backfill
    )
    try:
        if args.configure:
            identifier = scheduler.configure(
                args.configure,
                daily_time=args.at,
                timezone=args.timezone,
                enabled=args.enable,
                interval_seconds=args.every_hours * 3600
                if args.every_hours is not None
                else None,
            )
            print(json.dumps({"schedule_id": identifier, "enabled": args.enable}))
        elif args.list:
            with SessionFactory() as session:
                schedules = session.scalars(
                    select(ImportSchedule).order_by(ImportSchedule.id)
                ).all()
                print(
                    json.dumps(
                        [
                            {
                                "id": s.id,
                                "import_key": s.import_key,
                                "enabled": bool(s.enabled),
                                "timezone": s.timezone,
                                "daily_time": s.daily_time
                                if s.interval_seconds is None
                                else None,
                                "interval_seconds": s.interval_seconds,
                                "next_run_utc": s.next_run_at.isoformat(),
                            }
                            for s in schedules
                        ]
                    )
                )
        elif args.run:
            print(
                json.dumps({"execution_id": scheduler.execute(args.run, manual=True)})
            )
        elif args.tick:
            print(json.dumps({"execution_ids": scheduler.tick()}))
        else:
            stop = threading.Event()
            signal.signal(signal.SIGINT, lambda *_: stop.set())
            signal.signal(signal.SIGTERM, lambda *_: stop.set())
            with worker_heartbeat(
                SessionFactory, mode="manual" if args.serve_manual else "running"
            ):
                while not stop.is_set():
                    try:
                        from app.domain.obp_reports.service import purge_drafts

                        purge_drafts(SessionFactory)
                        if args.serve_manual:
                            scheduler.tick_manual()
                        else:
                            scheduler.tick()
                        from app.domain.pack_audit.service import (
                            tick as pack_audit_tick,
                        )

                        pack_audit_tick(SessionFactory)
                        from app.domain.uploads.service import tick as upload_tick

                        upload_tick(SessionFactory)
                        from app.domain.exceptions.rule_engine import (
                            run_pending as repeat_rule_tick,
                        )

                        repeat_rule_tick(SessionFactory, stop=stop)
                        from app.core.config import get_settings
                        from app.domain.investigations.hub_sync import tick as hub_tick

                        if not args.serve_manual:
                            hub_tick(SessionFactory, get_settings())
                    except Exception:  # noqa: BLE001 - retry infrastructure on next poll, without leaking driver text
                        print(
                            "Scheduler tick failed; inspect database readiness.",
                            flush=True,
                        )
                    stop.wait(15)
    except Exception:  # noqa: BLE001 - do not expose configuration or SQL parameter values
        parser.exit(
            1,
            "Scheduler operation failed; check configuration, migrations and execution records.\n",
        )


if __name__ == "__main__":
    main()
