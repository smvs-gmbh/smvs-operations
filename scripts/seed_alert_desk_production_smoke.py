"""Explicit owner-authorised additive smoke fixture; no invitations or API traffic."""

import argparse
import json

from sqlalchemy import text

from app.core.config import get_settings
from app.core.db.session import SessionFactory
from app.domain.investigations import smoke_seed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--actor-id", type=int, required=True)
    parser.add_argument(
        "--confirm-production-smoke", action="store_true", required=True
    )
    parser.add_argument(
        "--apply", action="store_true", help="Default is a rolled-back preview."
    )
    args = parser.parse_args()
    settings = get_settings()
    if not (
        settings.environment == "production"
        and settings.portal_auth_enabled
        and settings.alert_desk_production_enabled
        and settings.db_name == "smvs_operations"
    ):
        raise RuntimeError(
            "Use the explicitly enabled, authenticated production configuration."
        )
    with SessionFactory() as session:
        hostname = session.execute(text("SELECT @@hostname")).scalar_one()
        if not hostname.startswith("node220544-"):
            raise RuntimeError(
                "Refuse a smoke write outside the identified Operations database."
            )
        pointers = {
            table: session.execute(
                text("SELECT * FROM " + table + " ORDER BY name")
            ).all()
            for table in ["current_publications", "participant_publications"]
        }
        result = smoke_seed.create(
            session,
            actor_id=args.actor_id,
            mah_email="reinhold.sojer@smvo.ch",
            end_user_email="nicolas.florin@smvo.ch",
        )
        for table, before in pointers.items():
            if (
                before
                != session.execute(
                    text("SELECT * FROM " + table + " ORDER BY name")
                ).all()
            ):
                raise RuntimeError(
                    "Publication changed during seeding; retry when imports are quiet."
                )
        if args.apply:
            session.commit()
        else:
            session.rollback()
    print(json.dumps({"applied": args.apply, "email_sent": False, **result}, indent=2))


if __name__ == "__main__":
    main()
