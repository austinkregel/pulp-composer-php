"""
Build Composer package version metadata dicts for API / repository responses.

Kept separate from :mod:`pulp_composer.app.models` so callers can import without
pulling in Django model registration or aiohttp.
"""

from __future__ import annotations

from typing import Any, Protocol


class _ComposerContentLike(Protocol):
    """Minimal surface used by :func:`composer_version_dict`."""

    name: str
    version: str
    version_normalized: str
    package_type: str
    description: str
    keywords: list[Any]
    homepage: str
    license_list: list[Any]
    authors: list[Any]
    require: dict[str, Any]
    require_dev: dict[str, Any]
    conflict: dict[str, Any]
    replace: dict[str, Any]
    provide: dict[str, Any]
    suggest: dict[str, Any]
    autoload: dict[str, Any]
    extra: dict[str, Any]
    support: dict[str, Any]
    funding: list[Any]
    time: str
    dist_url: str
    dist_type: str
    dist_reference: str
    dist_shasum: str
    source_url: str
    source_type: str
    source_reference: str
    relative_path: str
    is_dev_version: bool


def composer_version_dict(content: _ComposerContentLike) -> dict[str, Any]:
    """Rebuild Composer package version metadata for API responses."""
    data: dict[str, Any] = {
        "name": content.name,
        "version": content.version,
        "version_normalized": content.version_normalized or content.version,
        "type": content.package_type or "library",
    }
    if content.description:
        data["description"] = content.description
    if content.keywords:
        data["keywords"] = content.keywords
    if content.homepage:
        data["homepage"] = content.homepage
    if content.license_list:
        data["license"] = content.license_list
    if content.authors:
        data["authors"] = content.authors
    if content.require:
        data["require"] = content.require
    if content.require_dev:
        data["require-dev"] = content.require_dev
    if content.conflict:
        data["conflict"] = content.conflict
    if content.replace:
        data["replace"] = content.replace
    if content.provide:
        data["provide"] = content.provide
    if content.suggest:
        data["suggest"] = content.suggest
    if content.autoload:
        data["autoload"] = content.autoload
    if content.extra:
        data["extra"] = content.extra
    if content.support:
        data["support"] = content.support
    if content.funding:
        data["funding"] = content.funding
    if content.time:
        data["time"] = content.time
    dist: dict[str, Any] = {}
    if content.relative_path:
        dist["url"] = content.relative_path
    elif content.dist_url:
        dist["url"] = content.dist_url
    if content.dist_type:
        dist["type"] = content.dist_type
    if content.dist_reference:
        dist["reference"] = content.dist_reference
    if content.dist_shasum:
        dist["shasum"] = content.dist_shasum
    if dist:
        data["dist"] = dist
    src: dict[str, Any] = {}
    if content.source_url:
        src["url"] = content.source_url
    if content.source_type:
        src["type"] = content.source_type
    if content.source_reference:
        src["reference"] = content.source_reference
    if src:
        data["source"] = src
    return data


__all__ = ["composer_version_dict"]
