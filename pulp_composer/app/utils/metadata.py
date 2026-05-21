"""
Composer v2 metadata helpers (minifier compatible with composer/metadata-minifier).
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any


def expand_minified_versions(versions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Expand a minified version list (Composer 2.0) into full per-version dicts.

    Mirrors ``Composer\\MetadataMinifier\\MetadataMinifier::expand``.
    """
    expanded: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for version_data in versions:
        if current is None:
            current = dict(version_data)
            expanded.append(deepcopy(current))
            continue
        for key, val in version_data.items():
            if val == "__unset":
                current.pop(key, None)
            else:
                current[key] = val
        expanded.append(deepcopy(current))
    return expanded


def packages_json_for_versions(
    package_name: str, versions: list[dict[str, Any]], minified: bool = False
) -> dict[str, Any]:
    """Build the top-level object for a single ``p2/{package}.json`` response."""
    body: dict[str, Any] = {"packages": {package_name: versions}}
    if minified:
        body["minified"] = "composer/2.0"
    return body
