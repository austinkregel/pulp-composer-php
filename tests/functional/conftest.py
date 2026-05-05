"""Fixtures for live Pulp API tests."""

from __future__ import annotations

import os
import time
import typing as t

import pytest
import requests


@pytest.fixture(scope="session")
def pulp_base_url() -> str:
    return os.environ.get("PULP_API_BASE", "http://127.0.0.1:8080").rstrip("/")


@pytest.fixture(scope="session")
def pulp_auth() -> tuple[str, str]:
    return (
        os.environ.get("PULP_USER", "admin"),
        os.environ.get("PULP_PASSWORD", "admin"),
    )


@pytest.fixture(scope="session")
def pulp_requests(pulp_base_url: str, pulp_auth: tuple[str, str]) -> tuple[requests.Session, str]:
    session = requests.Session()
    session.auth = pulp_auth
    session.headers["Content-Type"] = "application/json"
    return session, pulp_base_url


@pytest.fixture(scope="session")
def pulp_live(pulp_requests: tuple[requests.Session, str]) -> tuple[requests.Session, str]:
    session, base = pulp_requests
    try:
        r = session.get(f"{base}/pulp/api/v3/status/", timeout=10)
        r.raise_for_status()
    except Exception as exc:  # noqa: BLE001 — skip message for operators
        pytest.skip(f"Pulp not reachable at {base}: {exc}")
    return session, base


def abs_url(base: str, href: str) -> str:
    """Pulp often returns absolute-path hrefs (no scheme/host)."""
    if href.startswith("http://") or href.startswith("https://"):
        return href
    return f"{base.rstrip('/')}/{href.lstrip('/')}"


def wait_for_task(
    session: requests.Session,
    task_href: str,
    *,
    timeout_s: int = 300,
    poll_s: float = 1.0,
) -> dict[str, t.Any]:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        r = session.get(task_href, timeout=30)
        r.raise_for_status()
        body = r.json()
        state = body.get("state")
        if state in ("completed", "failed", "canceled"):
            if state != "completed":
                raise AssertionError(f"Task {task_href} ended with state={state}: {body}")
            return body
        time.sleep(poll_s)
    raise TimeoutError(f"Task {task_href} did not finish within {timeout_s}s")
