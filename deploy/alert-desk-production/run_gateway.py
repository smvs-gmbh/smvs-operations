"""Start the minimal production participant gateway without backend credentials."""

import json
import os
import sys
from pathlib import Path

KEYS = {
    "ENVIRONMENT", "ALERT_DESK_PRODUCTION_ENABLED", "ALERT_DESK_PILOT_SECRET",
    "ALERT_DESK_PUBLIC_ORIGIN", "ALERT_DESK_PRIVATE_ORIGIN",
    "ALERT_DESK_PRIVATE_CA", "ALERT_DESK_TRUST_EDGE_IP",
}


def main():
    import uvicorn

    path = Path(os.environ["SMVS_ALERT_DESK_CONFIG"]).resolve()
    stat = path.stat()
    if stat.st_uid != os.getuid() or stat.st_mode & 0o077:
        raise RuntimeError("Production gateway configuration must be owner-only.")
    config = json.loads(path.read_text())
    if set(config) != KEYS or not all(isinstance(v, str) for v in config.values()):
        raise RuntimeError("Only the explicit gateway configuration keys are permitted.")
    if config["ENVIRONMENT"] != "production":
        raise RuntimeError("This launcher requires production configuration.")
    if config["ALERT_DESK_PILOT_SECRET"].startswith("REPLACE_"):
        raise RuntimeError("Replace the example participant credential.")
    # Never pass ambient source, DB, SMTP or registration secrets to this process.
    retained = {k: v for k, v in os.environ.items() if k in {"PATH", "HOME", "LANG", "TZ"}}
    os.environ.clear()
    os.environ.update(retained)
    os.environ.update(config)
    release = Path(__file__).resolve().parents[2]
    os.chdir(release)
    sys.path.insert(0, str(release))
    from app.alert_desk.settings import AlertDeskSettings

    AlertDeskSettings(_env_file=None).require_enabled()
    uvicorn.run("app.alert_desk.web:local_app", factory=True,
                host="127.0.0.1", port=8014, access_log=False, proxy_headers=False)


if __name__ == "__main__":
    main()
