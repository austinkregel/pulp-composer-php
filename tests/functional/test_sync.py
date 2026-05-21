"""Sync workflow against Packagist (network)."""

from __future__ import annotations

import uuid

import pytest

from tests.functional.conftest import abs_url, wait_for_task


@pytest.mark.functional
def test_sync_psr_log(pulp_live):
    session, base = pulp_live
    suffix = uuid.uuid4().hex[:8]
    remote_name = f"sync-remote-{suffix}"
    repo_name = f"sync-repo-{suffix}"

    r = session.post(
        f"{base}/pulp/api/v3/remotes/composer/composer/",
        json={
            "name": remote_name,
            "url": "https://repo.packagist.org",
            "includes": ["psr/log"],
        },
    )
    assert r.status_code == 201, r.text
    remote_href = abs_url(base, r.json()["pulp_href"])

    r = session.post(
        f"{base}/pulp/api/v3/repositories/composer/composer/",
        json={"name": repo_name, "remote": remote_href},
    )
    assert r.status_code == 201, r.text
    repo_href = abs_url(base, r.json()["pulp_href"])

    r = session.post(f"{repo_href}sync/", json={})
    assert r.status_code == 202, r.text
    task_href = abs_url(base, r.json()["task"])
    wait_for_task(session, task_href)

    r = session.get(
        f"{base}/pulp/api/v3/content/composer/packages/",
        params={"name": "psr/log"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["count"] >= 1
