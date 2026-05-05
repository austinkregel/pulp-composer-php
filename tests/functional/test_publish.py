"""Publish task after sync."""

from __future__ import annotations

import uuid

import pytest

from tests.functional.conftest import abs_url, wait_for_task


@pytest.mark.functional
def test_publish_repository_version(pulp_live):
    session, base = pulp_live
    suffix = uuid.uuid4().hex[:8]
    remote_name = f"pub-remote-{suffix}"
    repo_name = f"pub-repo-{suffix}"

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
    wait_for_task(session, abs_url(base, r.json()["task"]))

    r = session.get(repo_href)
    assert r.status_code == 200
    ver_href = abs_url(base, r.json()["latest_version_href"])

    r = session.post(
        f"{base}/pulp/api/v3/publications/composer/composer/",
        json={"repository": repo_href},
    )
    assert r.status_code == 202, r.text
    task_body = wait_for_task(session, abs_url(base, r.json()["task"]))
    pub_href = abs_url(base, task_body["created_resources"][0])
    assert "publications/composer" in pub_href

    r = session.get(pub_href)
    assert r.status_code == 200
    assert abs_url(base, r.json()["repository_version"]) == ver_href
