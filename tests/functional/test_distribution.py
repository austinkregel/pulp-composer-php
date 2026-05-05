"""Distribution and Composer v2 metadata URLs."""

from __future__ import annotations

import uuid

import pytest

from tests.functional.conftest import abs_url, wait_for_task


@pytest.mark.functional
def test_distribution_serves_composer_v2_metadata(pulp_live):
    session, base = pulp_live
    suffix = uuid.uuid4().hex[:8]
    remote_name = f"dist-remote-{suffix}"
    repo_name = f"dist-repo-{suffix}"
    dist_name = f"dist-{suffix}"
    base_path = f"composer/test-{suffix}"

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

    r = session.post(
        f"{base}/pulp/api/v3/publications/composer/composer/",
        json={"repository": repo_href},
    )
    assert r.status_code == 202, r.text
    pub_href = abs_url(
        base,
        wait_for_task(session, abs_url(base, r.json()["task"]))["created_resources"][0],
    )

    r = session.post(
        f"{base}/pulp/api/v3/distributions/composer/composer/",
        json={
            "name": dist_name,
            "base_path": base_path,
            "publication": pub_href,
        },
    )
    assert r.status_code == 202, r.text
    wait_for_task(session, abs_url(base, r.json()["task"]))

    content_base = f"{base}/pulp/content/{base_path}"
    r = session.get(f"{content_base}/packages.json")
    assert r.status_code == 200
    meta = r.json()
    assert meta.get("metadata-url") == "p2/%package%.json"
    assert "psr/log" in meta.get("available-packages", [])

    r = session.get(f"{content_base}/p2/psr/log.json")
    assert r.status_code == 200
    pkg = r.json()
    assert "packages" in pkg
    assert "psr/log" in pkg["packages"]
    assert len(pkg["packages"]["psr/log"]) >= 1
