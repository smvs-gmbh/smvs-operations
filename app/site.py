"""Shared public identity/footer. No database or service credentials required."""

import html
import json
import os
import re
import subprocess
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOOTER = ROOT / "app/portal/templates/site_footer.html"
FOOTER_CSS = ROOT / "app/portal/static/site-footer.css"


@lru_cache(maxsize=1)
def site_version():
    value = os.environ.get("SMVS_RELEASE_COMMIT", "")
    if re.fullmatch(r"[a-f0-9]{40}", value):
        return value[:8]
    try:
        metadata = json.loads((ROOT / "RELEASE.json").read_text())
        value = metadata.get("source_commit") or metadata.get("build_id", "")
        if re.fullmatch(r"[a-f0-9]{40,64}", value):
            return value[:8]
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    if re.fullmatch(r"[a-f0-9]{40}", ROOT.name):
        return ROOT.name[:8]
    if (ROOT / ".git").exists():
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--short=8", "HEAD"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=1,
                check=True,
            )
            if re.fullmatch(r"[a-f0-9]{7,40}", result.stdout.strip()):
                return result.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    return "Not supplied"


def configure_templates(templates, css_url):
    from jinja2 import ChoiceLoader, FileSystemLoader

    templates.env.loader = ChoiceLoader(
        [templates.env.loader, FileSystemLoader(str(FOOTER.parent))]
    )
    templates.env.globals.update(site_version=site_version, site_footer_css=css_url)


def decorate_html(document, css_url="/assets/site-footer.css"):
    """Fixed static Connect pages share the footer without a new template dependency."""
    footer = FOOTER.read_text().replace(
        "{{ site_version() }}", html.escape(site_version())
    )
    link = '<link rel="stylesheet" href="' + html.escape(css_url, quote=True) + '">'
    return document.replace("</head>", link + "</head>").replace(
        "</body>", footer + "</body>"
    )
