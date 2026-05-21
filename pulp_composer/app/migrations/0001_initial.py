# Generated manually for pulp_composer; adjust core dependency if your pulpcore build differs.

import django.db.models.deletion
from django.db import migrations, models

from pulpcore.plugin.util import get_domain_pk


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("core", "0091_systemid"),
    ]

    operations = [
        migrations.CreateModel(
            name="ComposerRemote",
            fields=[
                (
                    "remote_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        related_name="composer_composerremote",
                        serialize=False,
                        to="core.remote",
                    ),
                ),
                ("includes", models.JSONField(blank=True, default=list)),
                ("excludes", models.JSONField(blank=True, default=list)),
                ("include_dev_versions", models.BooleanField(default=False)),
            ],
            options={
                "default_related_name": "%(app_label)s_%(model_name)s",
                "permissions": [
                    ("manage_roles_composerremote", "Can manage roles on composer remotes"),
                ],
            },
            bases=("core.remote",),
        ),
        migrations.CreateModel(
            name="ComposerPublication",
            fields=[
                (
                    "publication_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        related_name="composer_composerpublication",
                        serialize=False,
                        to="core.publication",
                    ),
                ),
            ],
            options={
                "default_related_name": "%(app_label)s_%(model_name)s",
                "permissions": [
                    ("manage_roles_composerpublication", "Can manage roles on composer publications"),
                ],
            },
            bases=("core.publication",),
        ),
        migrations.CreateModel(
            name="ComposerDistribution",
            fields=[
                (
                    "distribution_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        related_name="composer_composerdistribution",
                        serialize=False,
                        to="core.distribution",
                    ),
                ),
            ],
            options={
                "default_related_name": "%(app_label)s_%(model_name)s",
                "permissions": [
                    ("manage_roles_composerdistribution", "Can manage roles on composer distributions"),
                ],
            },
            bases=("core.distribution",),
        ),
        migrations.CreateModel(
            name="ComposerRepository",
            fields=[
                (
                    "repository_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        related_name="composer_composerrepository",
                        serialize=False,
                        to="core.repository",
                    ),
                ),
                ("autopublish", models.BooleanField(default=False)),
            ],
            options={
                "default_related_name": "%(app_label)s_%(model_name)s",
                "permissions": [
                    ("sync_composerrepository", "Can start a sync task"),
                    ("modify_composerrepository", "Can modify content of the repository"),
                    ("manage_roles_composerrepository", "Can manage roles on composer repositories"),
                ],
            },
            bases=("core.repository",),
        ),
        migrations.CreateModel(
            name="ComposerPackageContent",
            fields=[
                (
                    "content_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        related_name="composer_composerpackagecontent",
                        serialize=False,
                        to="core.content",
                    ),
                ),
                ("name", models.TextField(db_index=True)),
                ("version", models.TextField()),
                ("version_normalized", models.TextField(blank=True)),
                ("package_type", models.TextField(blank=True, default="library")),
                ("description", models.TextField(blank=True)),
                ("keywords", models.JSONField(blank=True, default=list)),
                ("homepage", models.TextField(blank=True)),
                ("license_list", models.JSONField(blank=True, default=list)),
                ("authors", models.JSONField(blank=True, default=list)),
                ("require", models.JSONField(blank=True, default=dict)),
                ("require_dev", models.JSONField(blank=True, default=dict)),
                ("conflict", models.JSONField(blank=True, default=dict)),
                ("replace", models.JSONField(blank=True, default=dict)),
                ("provide", models.JSONField(blank=True, default=dict)),
                ("suggest", models.JSONField(blank=True, default=dict)),
                ("autoload", models.JSONField(blank=True, default=dict)),
                ("extra", models.JSONField(blank=True, default=dict)),
                ("support", models.JSONField(blank=True, default=dict)),
                ("funding", models.JSONField(blank=True, default=list)),
                ("time", models.TextField(blank=True)),
                ("dist_url", models.TextField(blank=True)),
                ("dist_type", models.TextField(blank=True, default="zip")),
                ("dist_reference", models.TextField(blank=True)),
                ("dist_shasum", models.TextField(blank=True)),
                ("source_url", models.TextField(blank=True)),
                ("source_type", models.TextField(blank=True)),
                ("source_reference", models.TextField(blank=True)),
                ("relative_path", models.TextField(db_index=True)),
                ("sha256", models.CharField(blank=True, db_index=True, default="", max_length=64)),
                ("is_dev_version", models.BooleanField(default=False)),
                (
                    "_pulp_domain",
                    models.ForeignKey(
                        default=get_domain_pk,
                        on_delete=django.db.models.deletion.PROTECT,
                        to="core.domain",
                    ),
                ),
            ],
            options={
                "default_related_name": "%(app_label)s_%(model_name)s",
                "unique_together": {("name", "version", "relative_path", "_pulp_domain")},
            },
            bases=("core.content",),
        ),
    ]
