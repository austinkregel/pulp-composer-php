"""CRUD smoke tests for Composer API objects."""

from __future__ import annotations

import uuid

import pytest

from tests.functional.conftest import abs_url


@pytest.mark.functional
def test_remote_repository_crud(pulp_live):
    session, base = pulp_live
    suffix = uuid.uuid4().hex[:8]
    remote_name = f"test-remote-{suffix}"
    repo_name = f"test-repo-{suffix}"

    r = session.post(
        f"{base}/pulp/api/v3/remotes/composer/composer/",
        json={
            "name": remote_name,
            "url": "https://repo.packagist.org",
            "includes": ["psr/log"],
        },
    )
    assert r.status_code == 201, r.text
    remote = r.json()
    remote_href = abs_url(base, remote["pulp_href"])

    r = session.post(
        f"{base}/pulp/api/v3/repositories/composer/composer/",
        json={"name": repo_name, "remote": remote_href},
    )
    assert r.status_code == 201, r.text
    repo = r.json()
    repo_href = abs_url(base, repo["pulp_href"])

    r = session.get(f"{base}/pulp/api/v3/remotes/composer/composer/")
    assert r.status_code == 200
    names = {item["name"] for item in r.json().get("results", [])}
    assert remote_name in names

    r = session.get(f"{base}/pulp/api/v3/repositories/composer/composer/")
    assert r.status_code == 200
    names = {item["name"] for item in r.json().get("results", [])}
    assert repo_name in names

    r = session.get(repo_href)
    assert r.status_code == 200
    assert r.json()["name"] == repo_name
