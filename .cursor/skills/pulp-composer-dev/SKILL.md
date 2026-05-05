---
name: pulp-composer-dev
description: Develops and validates the pulp-composer Pulp 3 plugin—Composer v2 sync, Docker Compose against pulp/pulp, pytest with PYTEST_DISABLE_PLUGIN_AUTOLOAD, and Pulp-aligned commit messages. Use when working in pulp-plugins on pulp_composer, Docker testing, CI failures, or release checks.
---

# pulp-composer development workflow

## Quick checks

1. **Lint/format**: `ruff check pulp_composer tests` and `ruff format pulp_composer tests`.
2. **Unit tests**: `export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` then `pytest tests/unit -v`.
3. **Live stack**: `docker compose up --build -d`, wait for `/pulp/api/v3/status/`, `pulpcore-manager reset-admin-password --password admin`, then `pytest tests/functional -v` with same env var.

## When changing the plugin image

Rebuild: `docker compose build --no-cache pulp && docker compose up -d`. After model changes in a real Pulp shell: `pulpcore-manager makemigrations composer` / `migrate`.

## Commits (Pulp policy)

If AI tools were used, add a trailer such as `Assisted-by: Cursor` or `Generated-by: <tool>` and ensure the message states **what** and **why**. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Reference docs in repo

Internal notes live under [.cursor/docs/](.cursor/docs/) (architecture, Packagist API, Composer repo format). Prefer them for design decisions before inventing new behavior.
