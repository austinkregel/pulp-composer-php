from gettext import gettext as _

from pulpcore.plugin.serializers import (
    DetailRelatedField,
    DistributionSerializer,
    PublicationSerializer,
    RemoteSerializer,
    RepositorySerializer,
    RepositorySyncURLSerializer,
    SingleArtifactContentSerializer,
)
from rest_framework import serializers

from pulp_composer.app import models


class ComposerPackageContentSerializer(SingleArtifactContentSerializer):
    """Serializer for Composer package content (one version + dist artifact)."""

    name = serializers.CharField(read_only=True)
    version = serializers.CharField(read_only=True)
    version_normalized = serializers.CharField(read_only=True)
    package_type = serializers.CharField(read_only=True)
    description = serializers.CharField(read_only=True)
    sha256 = serializers.CharField(read_only=True)
    is_dev_version = serializers.BooleanField(read_only=True)

    class Meta:
        fields = SingleArtifactContentSerializer.Meta.fields + (
            "name",
            "version",
            "version_normalized",
            "package_type",
            "description",
            "sha256",
            "is_dev_version",
        )
        model = models.ComposerPackageContent


class ComposerRemoteSerializer(RemoteSerializer):
    """Serializer for Composer remotes."""

    includes = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
        help_text=_("Package names to sync; empty uses repository package list endpoint."),
    )
    excludes = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
    )
    include_dev_versions = serializers.BooleanField(required=False, default=False)

    class Meta:
        fields = RemoteSerializer.Meta.fields + (
            "includes",
            "excludes",
            "include_dev_versions",
        )
        model = models.ComposerRemote


class ComposerRepositorySerializer(RepositorySerializer):
    """Serializer for Composer repositories."""

    autopublish = serializers.BooleanField(required=False, default=False)

    class Meta:
        fields = RepositorySerializer.Meta.fields + ("autopublish",)
        model = models.ComposerRepository


class ComposerPublicationSerializer(PublicationSerializer):
    """Serializer for Composer publications."""

    class Meta:
        fields = PublicationSerializer.Meta.fields
        model = models.ComposerPublication


class ComposerDistributionSerializer(DistributionSerializer):
    """Serializer for Composer distributions."""

    publication = DetailRelatedField(
        required=False,
        allow_null=True,
        help_text=_("Publication to serve."),
        view_name_pattern=r"publications(-.*/.*)?-detail",
        queryset=models.ComposerPublication.objects.exclude(complete=False),
    )

    class Meta:
        fields = DistributionSerializer.Meta.fields + ("publication",)
        model = models.ComposerDistribution


__all__ = [
    "ComposerDistributionSerializer",
    "ComposerPackageContentSerializer",
    "ComposerPublicationSerializer",
    "ComposerRemoteSerializer",
    "ComposerRepositorySerializer",
    "RepositorySyncURLSerializer",
]
