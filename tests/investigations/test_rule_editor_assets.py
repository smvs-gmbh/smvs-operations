"""The editor must load matching browser code even after a cached older UI."""

import hashlib
import re

import pytest
from fastapi.testclient import TestClient

from app.portal.exception_rule_routes import script_revision
from tests.investigations.test_rules_workspace import database as workspace_database


@pytest.fixture
def database(tmp_path):
    yield from workspace_database.__wrapped__(tmp_path)


@pytest.mark.parametrize(
    "path,asset",
    [
        ("/intelligence/exception-rules/new", "exception-rules.js"),
        ("/intelligence/exception-rules", "rule-order.js"),
    ],
)
def test_page_requests_content_matched_script_instead_of_old_cached_url(
    database, path, asset
):
    app, _, _ = database
    with TestClient(
        app, base_url="http://localhost:8021", client=("127.0.0.1", 1234)
    ) as client:
        response = client.get(path)
        match = re.search(
            r'<script src="([^"]*/' + re.escape(asset) + r'\?v=([a-f0-9]{16}))"',
            response.text,
        )
        assert match, (
            "A release-independent script URL can reuse incompatible cached code."
        )
        script = client.get(match[1])
        assert script.status_code == 200
        assert match[2] == hashlib.sha256(script.content).hexdigest()[:16]


def test_new_rule_cannot_submit_before_conditions_initialise(database):
    app, _, _ = database
    with TestClient(
        app, base_url="http://localhost:8021", client=("127.0.0.1", 1234)
    ) as client:
        html = client.get("/intelligence/exception-rules/new").text
        assert 'id="rule-editor-status"' in html
        assert "Loading conditions" in html
        for intent in ["save", "review_activation"]:
            assert re.search(
                r'<button[^>]*data-rule-editor-submit[^>]*disabled[^>]*value="'
                + intent
                + r'"',
                html,
            )
        assert re.search(
            r'<button[^>]*data-rule-editor-submit[^>]*disabled[^>]*formaction="[^"]*/preview"',
            html,
        )


def test_revision_is_derived_from_current_file_not_a_manually_bumped_constant(
    monkeypatch,
):
    from app.portal import exception_rule_routes

    monkeypatch.setattr(
        exception_rule_routes.Path, "read_bytes", lambda _: b"previous editor"
    )
    previous = script_revision("exception-rules.js")
    monkeypatch.setattr(
        exception_rule_routes.Path, "read_bytes", lambda _: b"current editor"
    )
    assert script_revision("exception-rules.js") != previous
