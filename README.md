# pulp-composer

[![CI](https://github.com/pulp/pulp_composer/actions/workflows/ci.yml/badge.svg)](https://github.com/pulp/pulp_composer/actions/workflows/ci.yml)

Pulp plugin adding **Composer** (PHP) repository support: sync from Packagist-compatible remotes, store package archives and metadata, and publish a Composer v2-style repository for `composer install`.

## Status

Initial release (`0.1.0`). Requires a running Pulp 3 with this package installed.

## Install

Use a **virtual environment** so dependencies (including `pulpcore`) stay isolated from your system Python.

```bash
cd /path/to/pulp-plugins
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -e .
```

To leave the venv: `deactivate`.

When developing against a local Pulp install, activate `.venv` first, then install or run commands from that environment.

### Migrations

Initial migrations declare a dependency on a `core` migration that exists across common pulpcore versions. If `django-admin migrate` fails because that dependency is missing, edit [`pulp_composer/app/migrations/0001_initial.py`](pulp_composer/app/migrations/0001_initial.py) and set `dependencies` to the latest applied `core` migration on your deployment (or regenerate with `django-admin makemigrations` in a configured Pulp environment).

## Test with Docker

This repo includes a small Compose stack that extends the official **[pulp/pulp](https://pulpproject.org/pulp-oci-images/)** image and installs `pulp-composer` from the build context (same layout as the [single-container quickstart](https://pulpproject.org/pulp-oci-images/docs/admin/tutorials/quickstart/)).

```bash
docker compose up --build -d
docker compose exec pulp bash -lc 'pulpcore-manager reset-admin-password'
curl -s http://127.0.0.1:8080/pulp/api/v3/status/ | head
```

- API and content app: `http://127.0.0.1:8080` (mapped to port 80 in the container).
- After **changing plugin code**, rebuild: `docker compose build --no-cache pulp && docker compose up -d`.
- **Faster iteration** without rebuilding: copy [`docker-compose.override.example.yml`](docker-compose.override.example.yml) to `docker-compose.override.yml` (gitignored), bring the stack up, then run `docker compose exec -u root pulp pip install -e /src` and `docker compose restart pulp`.
- Pin the upstream image: `docker compose build --build-arg PULP_BASE_IMAGE=pulp/pulp:3.65.0`.
- Apple Silicon / ARM hosts: if the image fails to run, add `platform: linux/amd64` under the `pulp` service in a local override file.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for Pulp Project expectations, including **AI-assisted / AI-generated** work, commit-message disclosure, and licensing.

## Documentation

- Internal references: [.cursor/docs/](.cursor/docs/)
- [Pulp plugin development](https://pulpproject.org/pulpcore/docs/dev/guides/plugin-walkthrough)

## Testing

Install test dependencies and run **unit** tests (no running Pulp required):

```bash
pip install -e ".[test]"
# Recommended when Pulpcore is installed: its pytest plugins are not needed here.
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
pytest tests/unit -v
```

**Functional** tests call a live Pulp API (e.g. Docker Compose on `http://127.0.0.1:8080`). They are skipped if Pulp is unreachable.

```bash
docker compose up --build -d
docker compose exec pulp bash -lc 'pulpcore-manager reset-admin-password --password admin'
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
pytest tests/functional -v
# Optional: PULP_API_BASE, PULP_USER, PULP_PASSWORD
```

CI runs lint (`ruff`), unit tests on Python 3.9 and 3.11, and functional tests against the Compose stack.

## Building sdist/wheel

```bash
pip install build
python -m build
```

## License

GPLv2+ — see [LICENSE](LICENSE) (align with other Pulp plugins).
