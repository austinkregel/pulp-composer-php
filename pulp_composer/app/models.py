from pathlib import PurePath

from aiohttp.web import json_response
from django.db import models
from pulpcore.plugin.models import (
    AutoAddObjPermsMixin,
    Content,
    Distribution,
    Publication,
    Remote,
    Repository,
)
from pulpcore.plugin.util import get_domain, get_domain_pk

from pulp_composer.app.utils.version_dict import composer_version_dict


class ComposerDistribution(Distribution, AutoAddObjPermsMixin):
    """Distribution that serves Composer v2 repository metadata and package files."""

    TYPE = "composer"

    @staticmethod
    def _json_not_found(detail: str):
        return json_response({"detail": detail}, status=404)

    def content_handler(self, path: str):
        """
        Serve ``packages.json`` and ``p2/{package}.json`` from repository or publication.

        Package archives are served via published artifacts / pass-through content.
        Unknown Composer metadata paths return 404 JSON; other paths return ``None``
        so the content app can try pass-through / static files.
        """
        path_obj = PurePath(path)
        parts = path_obj.parts
        if not parts:
            return None

        domain = get_domain()
        repo_ver = None
        if self.publication:
            repo_ver = self.publication.repository_version
        elif self.repository:
            repo_ver = self.repository.latest_version()

        is_composer_metadata = parts[0] == "packages.json" or (parts[0] == "p2" and len(parts) >= 2)

        if repo_ver is None:
            if is_composer_metadata:
                return self._json_not_found(
                    "No repository version available for this distribution."
                )
            return None

        qs = ComposerPackageContent.objects.filter(
            pk__in=repo_ver.content,
            _pulp_domain=domain,
        )

        if parts[0] == "packages.json":
            names = sorted(qs.values_list("name", flat=True).distinct())
            body = {
                "metadata-url": "p2/%package%.json",
                "available-packages": names,
            }
            return json_response(body)

        if parts[0] == "p2" and len(parts) >= 2:
            rel_path = "/".join(parts[1:])  # e.g. monolog/monolog.json
            dev_suffix = "~dev.json"
            if rel_path.endswith(dev_suffix):
                package_name = rel_path[: -len(dev_suffix)]
                is_dev = True
            elif rel_path.endswith(".json"):
                package_name = rel_path[: -len(".json")]
                is_dev = False
            else:
                return self._json_not_found("Invalid Composer metadata path.")

            packages = qs.filter(name__iexact=package_name)
            if not packages.exists():
                return self._json_not_found("Package not found.")

            versions = []
            for c in packages.order_by("-pulp_created"):
                if is_dev and not c.is_dev_version:
                    continue
                if not is_dev and c.is_dev_version:
                    continue
                versions.append(composer_version_dict(c))

            if not versions:
                return self._json_not_found("No matching package versions.")

            body = {"packages": {packages.first().name: versions}}
            return json_response(body)

        return None

    class Meta:
        default_related_name = "%(app_label)s_%(model_name)s"
        permissions = [
            ("manage_roles_composerdistribution", "Can manage roles on composer distributions"),
        ]


class ComposerPackageContent(Content):
    """A single Composer package version (one distributable archive)."""

    PROTECTED_FROM_RECLAIM = False
    TYPE = "composer"
    repo_key_fields = ("name", "version", "relative_path")

    name = models.TextField(db_index=True)
    version = models.TextField()
    version_normalized = models.TextField(blank=True)
    package_type = models.TextField(blank=True, default="library")
    description = models.TextField(blank=True)
    keywords = models.JSONField(default=list, blank=True)
    homepage = models.TextField(blank=True)
    license_list = models.JSONField(default=list, blank=True)
    authors = models.JSONField(default=list, blank=True)
    require = models.JSONField(default=dict, blank=True)
    require_dev = models.JSONField(default=dict, blank=True)
    conflict = models.JSONField(default=dict, blank=True)
    replace = models.JSONField(default=dict, blank=True)
    provide = models.JSONField(default=dict, blank=True)
    suggest = models.JSONField(default=dict, blank=True)
    autoload = models.JSONField(default=dict, blank=True)
    extra = models.JSONField(default=dict, blank=True)
    support = models.JSONField(default=dict, blank=True)
    funding = models.JSONField(default=list, blank=True)
    time = models.TextField(blank=True)

    dist_url = models.TextField(blank=True)
    dist_type = models.TextField(blank=True, default="zip")
    dist_reference = models.TextField(blank=True)
    dist_shasum = models.TextField(blank=True)

    source_url = models.TextField(blank=True)
    source_type = models.TextField(blank=True)
    source_reference = models.TextField(blank=True)

    relative_path = models.TextField(db_index=True)
    sha256 = models.CharField(max_length=64, db_index=True, blank=True, default="")
    is_dev_version = models.BooleanField(default=False)

    _pulp_domain = models.ForeignKey("core.Domain", default=get_domain_pk, on_delete=models.PROTECT)

    @staticmethod
    def init_from_artifact_and_relative_path(artifact, relative_path):
        """Not used for Composer MVP (metadata required to construct content)."""
        raise NotImplementedError("Composer packages require sync or API with full metadata")

    def __str__(self):
        return f"<{self._meta.object_name}: {self.name} {self.version}>"

    class Meta:
        default_related_name = "%(app_label)s_%(model_name)s"
        unique_together = ("name", "version", "relative_path", "_pulp_domain")


class ComposerPublication(Publication, AutoAddObjPermsMixin):
    """Publication for Composer repositories (pass-through + published layout)."""

    TYPE = "composer"

    class Meta:
        default_related_name = "%(app_label)s_%(model_name)s"
        permissions = [
            ("manage_roles_composerpublication", "Can manage roles on composer publications"),
        ]


class ComposerRemote(Remote, AutoAddObjPermsMixin):
    """Remote pointing at a Composer v2 repository (e.g. repo.packagist.org)."""

    TYPE = "composer"
    DEFAULT_DOWNLOAD_CONCURRENCY = 10

    includes = models.JSONField(
        default=list,
        blank=True,
        help_text="List of 'vendor/package' names to sync; empty syncs from remote package list.",
    )
    excludes = models.JSONField(
        default=list,
        blank=True,
        help_text="List of patterns (fnmatch) to exclude.",
    )
    include_dev_versions = models.BooleanField(
        default=False,
        help_text="Also fetch p2/{package}~dev.json for branch / dev metadata.",
    )

    class Meta:
        default_related_name = "%(app_label)s_%(model_name)s"
        permissions = [
            ("manage_roles_composerremote", "Can manage roles on composer remotes"),
        ]


class ComposerRepository(Repository, AutoAddObjPermsMixin):
    """Repository holding Composer package content."""

    TYPE = "composer"
    CONTENT_TYPES = [ComposerPackageContent]
    REMOTE_TYPES = [ComposerRemote]

    autopublish = models.BooleanField(default=False)

    class Meta:
        default_related_name = "%(app_label)s_%(model_name)s"
        permissions = [
            ("sync_composerrepository", "Can start a sync task"),
            ("modify_composerrepository", "Can modify content of the repository"),
            ("manage_roles_composerrepository", "Can manage roles on composer repositories"),
        ]

    def finalize_new_version(self, new_version):
        from pulpcore.plugin.repo_version_utils import (  # noqa: PLC0415
            remove_duplicates,
            validate_repo_version,
        )

        remove_duplicates(new_version)
        validate_repo_version(new_version)

    def on_new_version(self, version):
        super().on_new_version(version)
        if self.autopublish:
            from pulp_composer.app import tasks  # noqa: PLC0415

            tasks.publish(repository_version_pk=str(version.pk))


__all__ = [
    "ComposerDistribution",
    "ComposerPackageContent",
    "ComposerPublication",
    "ComposerRemote",
    "ComposerRepository",
    "composer_version_dict",
]
