from pulpcore.plugin import viewsets as core_viewsets
from pulpcore.plugin.actions import ModifyRepositoryActionMixin
from pulpcore.plugin.models import RepositoryVersion
from pulpcore.plugin.serializers import RepositorySyncURLSerializer
from pulpcore.plugin.tasking import dispatch
from rest_framework.decorators import action

from pulp_composer.app import models, serializers, tasks


class ComposerRepositoryViewSet(
    core_viewsets.RepositoryViewSet,
    ModifyRepositoryActionMixin,
    core_viewsets.RolesMixin,
):
    """CRUD and sync for Composer repositories."""

    endpoint_name = "composer"
    queryset = models.ComposerRepository.objects.all()
    serializer_class = serializers.ComposerRepositorySerializer
    queryset_filtering_required_permission = "composer.view_composerrepository"

    DEFAULT_ACCESS_POLICY = {
        "statements": [
            {
                "action": ["list", "my_permissions"],
                "principal": "authenticated",
                "effect": "allow",
            },
            {
                "action": ["create"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_perms:composer.add_composerrepository",
                    "has_remote_param_model_or_domain_or_obj_perms:composer.view_composerremote",
                ],
            },
            {
                "action": ["retrieve"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": "has_model_or_domain_or_obj_perms:composer.view_composerrepository",
            },
            {
                "action": ["destroy"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.delete_composerrepository",
                    "has_model_or_domain_or_obj_perms:composer.view_composerrepository",
                ],
            },
            {
                "action": ["update", "partial_update", "set_label", "unset_label"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.change_composerrepository",
                    "has_model_or_domain_or_obj_perms:composer.view_composerrepository",
                    "has_remote_param_model_or_domain_or_obj_perms:composer.view_composerremote",
                ],
            },
            {
                "action": ["sync"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.sync_composerrepository",
                    "has_remote_param_model_or_domain_or_obj_perms:composer.view_composerremote",
                    "has_model_or_domain_or_obj_perms:composer.view_composerrepository",
                ],
            },
            {
                "action": ["modify"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.modify_composerrepository",
                    "has_model_or_domain_or_obj_perms:composer.view_composerrepository",
                ],
            },
            {
                "action": ["list_roles", "add_role", "remove_role"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.manage_roles_composerrepository"
                ],
            },
        ],
        "creation_hooks": [
            {
                "function": "add_roles_for_object_creator",
                "parameters": {"roles": "composer.composerrepository_owner"},
            },
        ],
        "queryset_scoping": {"function": "scope_queryset"},
    }
    LOCKED_ROLES = {
        "composer.composerrepository_creator": ["composer.add_composerrepository"],
        "composer.composerrepository_owner": [
            "composer.view_composerrepository",
            "composer.change_composerrepository",
            "composer.delete_composerrepository",
            "composer.modify_composerrepository",
            "composer.sync_composerrepository",
            "composer.manage_roles_composerrepository",
        ],
        "composer.composerrepository_viewer": ["composer.view_composerrepository"],
    }

    @action(detail=True, methods=["post"], serializer_class=RepositorySyncURLSerializer)
    def sync(self, request, pk):
        """Sync from a Composer remote."""
        repository = self.get_object()
        serializer = RepositorySyncURLSerializer(
            data=request.data, context={"request": request, "repository_pk": pk}
        )
        serializer.is_valid(raise_exception=True)
        remote = serializer.validated_data.get("remote", repository.remote)
        mirror = serializer.validated_data.get("mirror")

        result = dispatch(
            tasks.sync,
            exclusive_resources=[repository],
            shared_resources=[remote],
            kwargs={
                "remote_pk": str(remote.pk),
                "repository_pk": str(repository.pk),
                "mirror": mirror,
            },
        )
        return core_viewsets.OperationPostponedResponse(result, request)


class ComposerRepositoryVersionViewSet(core_viewsets.RepositoryVersionViewSet):
    """Repository versions for Composer repositories."""

    parent_viewset = ComposerRepositoryViewSet

    DEFAULT_ACCESS_POLICY = {
        "statements": [
            {
                "action": ["list", "retrieve"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": "has_repository_model_or_domain_or_obj_perms:composer.view_composerrepository",
            },
            {
                "action": ["destroy"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_repository_model_or_domain_or_obj_perms:composer.delete_composerrepository",
                    "has_repository_model_or_domain_or_obj_perms:composer.view_composerrepository",
                ],
            },
        ],
    }


class ComposerPackageContentFilter(core_viewsets.ContentFilter):
    """Filters for Composer package content."""

    class Meta:
        model = models.ComposerPackageContent
        fields = {
            "name": ["exact", "in", "contains"],
            "version": ["exact", "contains"],
            "sha256": ["exact", "in"],
            "relative_path": ["exact", "contains"],
        }


class ComposerPackageContentViewSet(core_viewsets.ReadOnlyContentViewSet):
    """Read-only Composer package content (created by sync)."""

    endpoint_name = "packages"
    queryset = models.ComposerPackageContent.objects.all()
    serializer_class = serializers.ComposerPackageContentSerializer
    filterset_class = ComposerPackageContentFilter

    DEFAULT_ACCESS_POLICY = {
        "statements": [
            {
                "action": ["list", "retrieve"],
                "principal": "authenticated",
                "effect": "allow",
            },
        ],
        "queryset_scoping": {"function": "scope_queryset"},
    }


class ComposerRemoteViewSet(core_viewsets.RemoteViewSet, core_viewsets.RolesMixin):
    """Composer remotes."""

    endpoint_name = "composer"
    queryset = models.ComposerRemote.objects.all()
    serializer_class = serializers.ComposerRemoteSerializer
    queryset_filtering_required_permission = "composer.view_composerremote"

    DEFAULT_ACCESS_POLICY = {
        "statements": [
            {
                "action": ["list", "my_permissions"],
                "principal": "authenticated",
                "effect": "allow",
            },
            {
                "action": ["create"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": "has_model_or_domain_perms:composer.add_composerremote",
            },
            {
                "action": ["retrieve"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": "has_model_or_domain_or_obj_perms:composer.view_composerremote",
            },
            {
                "action": ["update", "partial_update", "set_label", "unset_label"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.change_composerremote",
                    "has_model_or_domain_or_obj_perms:composer.view_composerremote",
                ],
            },
            {
                "action": ["destroy"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.delete_composerremote",
                    "has_model_or_domain_or_obj_perms:composer.view_composerremote",
                ],
            },
            {
                "action": ["list_roles", "add_role", "remove_role"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.manage_roles_composerremote"
                ],
            },
        ],
        "creation_hooks": [
            {
                "function": "add_roles_for_object_creator",
                "parameters": {"roles": "composer.composerremote_owner"},
            },
        ],
        "queryset_scoping": {"function": "scope_queryset"},
    }
    LOCKED_ROLES = {
        "composer.composerremote_creator": ["composer.add_composerremote"],
        "composer.composerremote_owner": [
            "composer.view_composerremote",
            "composer.change_composerremote",
            "composer.delete_composerremote",
            "composer.manage_roles_composerremote",
        ],
        "composer.composerremote_viewer": ["composer.view_composerremote"],
    }


class ComposerPublicationViewSet(core_viewsets.PublicationViewSet, core_viewsets.RolesMixin):
    """Composer publications."""

    endpoint_name = "composer"
    queryset = models.ComposerPublication.objects.exclude(complete=False)
    serializer_class = serializers.ComposerPublicationSerializer
    queryset_filtering_required_permission = "composer.view_composerpublication"

    DEFAULT_ACCESS_POLICY = {
        "statements": [
            {
                "action": ["list", "my_permissions"],
                "principal": "authenticated",
                "effect": "allow",
            },
            {
                "action": ["create"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_perms:composer.add_composerpublication",
                    "has_repo_or_repo_ver_param_model_or_domain_or_obj_perms:"
                    "composer.view_composerrepository",
                ],
            },
            {
                "action": ["retrieve"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": "has_model_or_domain_or_obj_perms:composer.view_composerpublication",
            },
            {
                "action": ["destroy"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.delete_composerpublication",
                    "has_model_or_domain_or_obj_perms:composer.view_composerpublication",
                ],
            },
            {
                "action": ["list_roles", "add_role", "remove_role"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.manage_roles_composerpublication"
                ],
            },
        ],
        "creation_hooks": [
            {
                "function": "add_roles_for_object_creator",
                "parameters": {"roles": "composer.composerpublication_owner"},
            },
        ],
        "queryset_scoping": {"function": "scope_queryset"},
    }
    LOCKED_ROLES = {
        "composer.composerpublication_creator": ["composer.add_composerpublication"],
        "composer.composerpublication_owner": [
            "composer.view_composerpublication",
            "composer.delete_composerpublication",
            "composer.manage_roles_composerpublication",
        ],
        "composer.composerpublication_viewer": ["composer.view_composerpublication"],
    }

    def create(self, request):
        """Queue a publish task for a repository version."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        repository_version = serializer.validated_data.get("repository_version")
        if not repository_version:
            repository = serializer.validated_data.get("repository")
            repository_version = RepositoryVersion.latest(repository)

        result = dispatch(
            tasks.publish,
            shared_resources=[repository_version.repository],
            kwargs={"repository_version_pk": str(repository_version.pk)},
        )
        return core_viewsets.OperationPostponedResponse(result, request)


class ComposerDistributionViewSet(core_viewsets.DistributionViewSet, core_viewsets.RolesMixin):
    """Composer distributions."""

    endpoint_name = "composer"
    queryset = models.ComposerDistribution.objects.all()
    serializer_class = serializers.ComposerDistributionSerializer
    queryset_filtering_required_permission = "composer.view_composerdistribution"

    DEFAULT_ACCESS_POLICY = {
        "statements": [
            {
                "action": ["list", "my_permissions"],
                "principal": "authenticated",
                "effect": "allow",
            },
            {
                "action": ["create"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": "has_model_or_domain_perms:composer.add_composerdistribution",
            },
            {
                "action": ["retrieve"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": "has_model_or_domain_or_obj_perms:composer.view_composerdistribution",
            },
            {
                "action": ["update", "partial_update", "set_label", "unset_label"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.change_composerdistribution",
                    "has_model_or_domain_or_obj_perms:composer.view_composerdistribution",
                    "has_repo_or_repo_ver_param_model_or_domain_or_obj_perms:"
                    "composer.view_composerrepository",
                    "has_publication_param_model_or_domain_or_obj_perms:"
                    "composer.view_composerpublication",
                ],
            },
            {
                "action": ["destroy"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.delete_composerdistribution",
                    "has_model_or_domain_or_obj_perms:composer.view_composerdistribution",
                ],
            },
            {
                "action": ["list_roles", "add_role", "remove_role"],
                "principal": "authenticated",
                "effect": "allow",
                "condition": [
                    "has_model_or_domain_or_obj_perms:composer.manage_roles_composerdistribution"
                ],
            },
        ],
        "creation_hooks": [
            {
                "function": "add_roles_for_object_creator",
                "parameters": {"roles": "composer.composerdistribution_owner"},
            },
        ],
        "queryset_scoping": {"function": "scope_queryset"},
    }
    LOCKED_ROLES = {
        "composer.composerdistribution_creator": ["composer.add_composerdistribution"],
        "composer.composerdistribution_owner": [
            "composer.view_composerdistribution",
            "composer.change_composerdistribution",
            "composer.delete_composerdistribution",
            "composer.manage_roles_composerdistribution",
        ],
        "composer.composerdistribution_viewer": ["composer.view_composerdistribution"],
    }
