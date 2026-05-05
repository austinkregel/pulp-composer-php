"""Unit tests for composer_version_dict (pure utils, no Django)."""

from types import SimpleNamespace

from pulp_composer.app.utils.version_dict import composer_version_dict


def test_composer_version_dict_minimal():
    content = SimpleNamespace(
        name="psr/log",
        version="3.0.0",
        version_normalized="3.0.0.0",
        package_type="library",
        description="",
        keywords=[],
        homepage="",
        license_list=[],
        authors=[],
        require={},
        require_dev={},
        conflict={},
        replace={},
        provide={},
        suggest={},
        autoload={},
        extra={},
        support={},
        funding=[],
        time="",
        dist_url="",
        dist_type="zip",
        dist_reference="ref",
        dist_shasum="",
        source_url="",
        source_type="",
        source_reference="",
        relative_path="dist/psr/log/3.0.0/file.zip",
        is_dev_version=False,
    )
    data = composer_version_dict(content)
    assert data["name"] == "psr/log"
    assert data["version"] == "3.0.0"
    assert data["version_normalized"] == "3.0.0.0"
    assert data["type"] == "library"
    assert data["dist"]["url"] == "dist/psr/log/3.0.0/file.zip"
    assert data["dist"]["type"] == "zip"
    assert data["dist"]["reference"] == "ref"


def test_composer_version_dict_omits_empty_optional_fields():
    content = SimpleNamespace(
        name="a/b",
        version="1.0.0",
        version_normalized="",
        package_type="",
        description="",
        keywords=[],
        homepage="",
        license_list=[],
        authors=[],
        require={},
        require_dev={},
        conflict={},
        replace={},
        provide={},
        suggest={},
        autoload={},
        extra={},
        support={},
        funding=[],
        time="",
        dist_url="https://example.com/pkg.zip",
        dist_type="",
        dist_reference="",
        dist_shasum="",
        source_url="",
        source_type="",
        source_reference="",
        relative_path="",
        is_dev_version=False,
    )
    data = composer_version_dict(content)
    assert data["version_normalized"] == "1.0.0"
    assert data["type"] == "library"
    assert data["dist"]["url"] == "https://example.com/pkg.zip"
