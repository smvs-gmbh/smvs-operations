"""Build a committed gateway-only archive, with provenance and file hashes."""

import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

MODULES = {
    "app/site.py", "app/portal/templates/site_footer.html", "app/portal/static/site-footer.css",
    "app/__init__.py", "app/connect/__init__.py", "app/connect/protocol.py",
    "app/alert_desk/__init__.py", "app/alert_desk/web.py",
    "app/alert_desk/settings.py", "app/alert_desk/schema.py",
    "app/alert_desk/attachment_schema.py", "app/alert_desk/template_schema.py", "app/portal/static/portal.css",
    "deploy/connect/requirements.txt", "deploy/alert-desk-production/requirements.txt",
    "deploy/alert-desk-production/run_gateway.py",
}


def allowed(name):
    if name in MODULES:
        return True
    if name.startswith("app/alert_desk/"):
        return name.endswith((".html", ".js", ".css")) or name in {
            "app/alert_desk/brand/smvs-alert-desk-wide.png",
            "app/alert_desk/brand/smvs-alert-desk-narrow.png",
        }
    return name in {
        f"app/connect_preview/assets/{name}" for name in (
            "focused.css", "compact.css", "columns.css"
        )
    }


def main():
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", sys.argv[1] + "^{commit}"], text=True
    ).strip()
    names = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", commit], text=True
    ).splitlines()
    selected = sorted(name for name in names if allowed(name))
    if not MODULES.issubset(selected):
        raise RuntimeError("Gateway source modules missing from the selected commit.")
    source = subprocess.check_output(["git", "archive", commit, "--", *selected])
    output = Path(sys.argv[2])
    hashes = {}
    # Exclusive creation prevents silently replacing an earlier release artifact.
    with output.open("xb") as file:
        output.chmod(0o600)
        with tarfile.open(fileobj=file, mode="w:gz") as target:
            with tarfile.open(fileobj=io.BytesIO(source)) as archive:
                for member in archive:
                    if member.isdir():
                        continue
                    if member.name not in selected or not member.isfile():
                        raise RuntimeError("Refuse unexpected archive content.")
                    body = archive.extractfile(member).read()
                    hashes[member.name] = hashlib.sha256(body).hexdigest()
                    target.addfile(member, io.BytesIO(body))
            manifest = json.dumps({"source_commit": commit, "files": hashes}, indent=2).encode()
            member = tarfile.TarInfo("RELEASE.json")
            member.size, member.mode = len(manifest), 0o600
            target.addfile(member, io.BytesIO(manifest))
    print(json.dumps({"source_commit": commit, "files": len(hashes),
                      "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
