# Changelog

## 0.1.0 (2026-05-05)

Initial release.

### Features

- Composer v2 repository layout: dynamic `packages.json` and `p2/{vendor}/{package}.json` (and `~dev` variants when enabled).
- Sync from Packagist-compatible remotes using `packages.json` and per-package metadata; optional `includes` / `excludes` (fnmatch) and `include_dev_versions`.
- Publications use pass-through so synced artifacts keep stable `relative_path` values for clients.
- Django models, DRF API, and tasks aligned with Pulp 3 plugin patterns.

### Testing

- Unit tests for metadata minifier expansion and `composer_version_dict` helpers.
- Functional tests against a live Pulp instance (see README); run from a Git checkout (tests are not shipped in the PyPI wheel).
