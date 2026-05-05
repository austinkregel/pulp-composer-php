"""Unit tests for Composer metadata helpers (no Django)."""

from pulp_composer.app.utils.metadata import expand_minified_versions, packages_json_for_versions


def test_expand_minified_versions_empty():
    assert expand_minified_versions([]) == []


def test_expand_minified_versions_single():
    versions = [{"name": "a/b", "version": "1.0.0"}]
    out = expand_minified_versions(versions)
    assert len(out) == 1
    assert out[0] == {"name": "a/b", "version": "1.0.0"}


def test_expand_minified_versions_incremental():
    versions = [
        {"name": "psr/log", "version": "1.0.0", "description": "A"},
        {"description": "B"},
        {"version": "1.0.1"},
        {"description": "__unset"},
    ]
    out = expand_minified_versions(versions)
    assert len(out) == 4
    assert out[0] == {"name": "psr/log", "version": "1.0.0", "description": "A"}
    assert out[1]["description"] == "B"
    assert out[2]["version"] == "1.0.1"
    assert "description" not in out[3]


def test_packages_json_for_versions():
    body = packages_json_for_versions(
        "psr/log",
        [{"name": "psr/log", "version": "1.0.0"}],
        minified=False,
    )
    assert body == {"packages": {"psr/log": [{"name": "psr/log", "version": "1.0.0"}]}}


def test_packages_json_for_versions_minified_flag():
    body = packages_json_for_versions("a/b", [], minified=True)
    assert body["minified"] == "composer/2.0"
    assert body["packages"] == {"a/b": []}
