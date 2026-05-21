# Extend the official multiprocess Pulp image with pulp-composer (this repo).
# https://pulpproject.org/pulp-oci-images/docs/admin/tutorials/quickstart/
#
# Override base with: docker compose build --build-arg PULP_BASE_IMAGE=pulp/pulp:3.65.0

ARG PULP_BASE_IMAGE=pulp/pulp:stable
FROM ${PULP_BASE_IMAGE}

USER root
WORKDIR /tmp/pulp-composer-build
COPY pyproject.toml README.md ./
COPY pulp_composer ./pulp_composer
# --no-deps: keep the base image's pulpcore stack; only install this plugin package.
# Use a normal (non-editable) install so we can remove the build tree; `-e` would leave
# import paths pointing at /tmp/pulp-composer-build and break after `rm -rf`.
RUN pip install --no-cache-dir --no-deps . \
    && rm -rf /tmp/pulp-composer-build /root/.cache/pip

# Do NOT set USER here — the s6 init system (/init) must start as root
# to bootstrap Postgres, Redis, create encryption keys, and set file
# permissions. s6 drops privileges to the pulp user for individual services.
