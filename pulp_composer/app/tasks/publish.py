import logging
from gettext import gettext as _

from pulpcore.plugin import models as core_models

from pulp_composer.app import models
from pulp_composer.app.serializers import ComposerPublicationSerializer

log = logging.getLogger(__name__)


def publish(repository_version_pk):
    """
    Create a Composer publication for a repository version.

    Uses pass-through so package artifacts are served with the same ``relative_path``
    values produced at sync time. Composer metadata (``packages.json``, ``p2/*.json``)
    is generated dynamically by :class:`~pulp_composer.app.models.ComposerDistribution`.
    """
    repository_version = core_models.RepositoryVersion.objects.get(pk=repository_version_pk)

    log.info(
        _("Publishing Composer: repository={repo}, version={version}").format(
            repo=repository_version.repository.name,
            version=repository_version.number,
        )
    )

    with models.ComposerPublication.create(repository_version, pass_through=True) as publication:
        publication_pk = publication.pk
        log.info(
            _("Composer publication {pk} created for repository version {ver}").format(
                pk=publication_pk,
                ver=repository_version.pk,
            )
        )

    publication = models.ComposerPublication.objects.get(pk=publication_pk)
    # Task results are serialized without an HTTP request; hyperlinked fields may be
    # relative or omitted compared to API responses built with a request context.
    return ComposerPublicationSerializer(instance=publication, context={"request": None}).data
