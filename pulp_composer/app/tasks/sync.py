import json
import logging
from fnmatch import fnmatch
from gettext import gettext as _
from urllib.parse import urljoin, urlparse

from pulpcore.plugin.models import Artifact, Remote
from pulpcore.plugin.stages import (
    DeclarativeArtifact,
    DeclarativeContent,
    DeclarativeVersion,
    Stage,
)
from rest_framework.serializers import ValidationError

from pulp_composer.app import models
from pulp_composer.app.utils.metadata import expand_minified_versions

log = logging.getLogger(__name__)


def sync(remote_pk, repository_pk, mirror):
    """
    Sync Composer package metadata and archives from a remote repository.

    Expects the remote to expose a Composer v2 ``packages.json`` and ``metadata-url``
    (or a default ``/p2/%package%.json`` layout relative to the remote base URL).
    """
    remote = models.ComposerRemote.objects.get(pk=remote_pk)
    repository = models.ComposerRepository.objects.get(pk=repository_pk)

    if not remote.url:
        raise ValidationError(detail=_("A remote must have a url attribute to sync."))

    first_stage = ComposerFirstStage(remote)
    DeclarativeVersion(first_stage, repository, mirror).create()


class ComposerFirstStage(Stage):
    """Fetch Packagist-style p2 metadata and queue dist artifacts."""

    def __init__(self, remote: models.ComposerRemote):
        super().__init__()
        self.remote = remote

    def _excluded(self, package_name: str) -> bool:
        for pattern in self.remote.excludes or []:
            if fnmatch(package_name, pattern):
                return True
        return False

    @staticmethod
    def _expand_metadata_url(base: str, template: str, package_name: str, *, is_dev: bool) -> str:
        key = package_name.lower()
        if is_dev:
            key = f"{key}~dev"
        path = template.replace("%package%", key)
        if path.startswith("http://") or path.startswith("https://"):
            return path
        return urljoin(base.rstrip("/") + "/", path.lstrip("/"))

    async def _fetch_json(self, url: str) -> dict | None:
        downloader = self.remote.get_downloader(
            url=url,
            silence_errors_for_response_codes={404},
        )
        try:
            result = await downloader.run()
        except FileNotFoundError:
            return None
        with open(result.path, "rb") as body:
            raw = body.read()
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            log.warning("Invalid JSON from %s: %s", url, exc)
            return None

    @staticmethod
    def _normalize_license(lic):
        if lic is None:
            return []
        if isinstance(lic, str):
            return [lic]
        return list(lic)

    def _relative_path(self, pkg_name: str, version_dict: dict, dist: dict) -> str:
        parsed = urlparse(dist.get("url", ""))
        fname = parsed.path.rsplit("/", 1)[-1]
        if not fname:
            ref = dist.get("reference") or version_dict.get("version", "unknown")
            fname = f"{ref}.zip"
        version = version_dict.get("version", "unknown")
        return f"dist/{pkg_name}/{version}/{fname}"

    def _build_content(self, pkg_name: str, ver: dict, relative_path: str, *, is_dev: bool):
        dist = ver.get("dist") or {}
        src = ver.get("source") or {}
        lic = self._normalize_license(ver.get("license"))
        return models.ComposerPackageContent(
            name=pkg_name,
            version=ver.get("version", ""),
            version_normalized=ver.get("version_normalized") or ver.get("version", ""),
            package_type=ver.get("type") or "library",
            description=ver.get("description", ""),
            keywords=ver.get("keywords") or [],
            homepage=ver.get("homepage", ""),
            license_list=lic,
            authors=ver.get("authors") or [],
            require=ver.get("require") or {},
            require_dev=ver.get("require-dev") or ver.get("require_dev") or {},
            conflict=ver.get("conflict") or {},
            replace=ver.get("replace") or {},
            provide=ver.get("provide") or {},
            suggest=ver.get("suggest") or {},
            autoload=ver.get("autoload") or {},
            extra=ver.get("extra") or {},
            support=ver.get("support") or {},
            funding=ver.get("funding") or [],
            time=ver.get("time", "") or "",
            dist_url=dist.get("url", ""),
            dist_type=dist.get("type") or "zip",
            dist_reference=dist.get("reference", ""),
            dist_shasum=dist.get("shasum", ""),
            source_url=src.get("url", ""),
            source_type=src.get("type", ""),
            source_reference=src.get("reference", ""),
            relative_path=relative_path,
            is_dev_version=is_dev,
        )

    async def _process_package_metadata(self, base: str, template: str, package_name: str):
        for is_dev in (False, True):
            if is_dev and not self.remote.include_dev_versions:
                continue
            url = self._expand_metadata_url(base, template, package_name, is_dev=is_dev)
            data = await self._fetch_json(url)
            if not data:
                log.debug("No metadata at %s", url)
                continue
            packages = data.get("packages") or {}
            minified = data.get("minified") == "composer/2.0"
            for pkg_name, versions_raw in packages.items():
                versions = (
                    expand_minified_versions(versions_raw) if minified else list(versions_raw)
                )
                for ver in versions:
                    dist = ver.get("dist") or {}
                    if not dist.get("url"):
                        log.debug("Skipping %s %s — no dist URL", pkg_name, ver.get("version"))
                        continue
                    relative_path = self._relative_path(pkg_name, ver, dist)
                    content = self._build_content(pkg_name, ver, relative_path, is_dev=is_dev)
                    deferred = self.remote.policy != Remote.IMMEDIATE
                    artifact = Artifact()
                    d_artifact = DeclarativeArtifact(
                        artifact=artifact,
                        url=dist["url"],
                        relative_path=relative_path,
                        remote=self.remote,
                        deferred_download=deferred,
                    )
                    await self.put(DeclarativeContent(content=content, d_artifacts=[d_artifact]))

    async def run(self):
        base = self.remote.url.rstrip("/")
        root = await self._fetch_json(urljoin(base + "/", "packages.json"))
        if root is None:
            raise ValidationError(
                detail=_("Could not fetch packages.json from {url}").format(url=base)
            )

        template = root.get("metadata-url", "/p2/%package%.json")
        if self.remote.includes:
            package_names = list(self.remote.includes)
        else:
            package_names = root.get("available-packages")
        if not package_names:
            raise ValidationError(
                detail=_(
                    "No package list to sync. Set `includes` on the remote or use a repository "
                    "whose packages.json advertises `available-packages`."
                )
            )

        for pkg in package_names:
            if self._excluded(pkg):
                log.info("Skipping excluded package %s", pkg)
                continue
            await self._process_package_metadata(base, template, pkg)
