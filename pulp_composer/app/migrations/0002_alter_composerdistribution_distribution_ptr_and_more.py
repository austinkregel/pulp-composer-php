import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("composer", "0001_initial"),
        ("core", "0150_taskschedule_task_kwargs"),
    ]

    operations = [
        migrations.AlterField(
            model_name="composerdistribution",
            name="distribution_ptr",
            field=models.OneToOneField(
                auto_created=True,
                on_delete=django.db.models.deletion.CASCADE,
                parent_link=True,
                primary_key=True,
                serialize=False,
                to="core.distribution",
            ),
        ),
        migrations.AlterField(
            model_name="composerpackagecontent",
            name="content_ptr",
            field=models.OneToOneField(
                auto_created=True,
                on_delete=django.db.models.deletion.CASCADE,
                parent_link=True,
                primary_key=True,
                serialize=False,
                to="core.content",
            ),
        ),
        migrations.AlterField(
            model_name="composerpublication",
            name="publication_ptr",
            field=models.OneToOneField(
                auto_created=True,
                on_delete=django.db.models.deletion.CASCADE,
                parent_link=True,
                primary_key=True,
                serialize=False,
                to="core.publication",
            ),
        ),
        migrations.AlterField(
            model_name="composerremote",
            name="excludes",
            field=models.JSONField(
                blank=True,
                default=list,
                help_text="List of patterns (fnmatch) to exclude.",
            ),
        ),
        migrations.AlterField(
            model_name="composerremote",
            name="include_dev_versions",
            field=models.BooleanField(
                default=False,
                help_text="Also fetch p2/{package}~dev.json for branch / dev metadata.",
            ),
        ),
        migrations.AlterField(
            model_name="composerremote",
            name="includes",
            field=models.JSONField(
                blank=True,
                default=list,
                help_text="List of 'vendor/package' names to sync; empty syncs from remote package list.",
            ),
        ),
        migrations.AlterField(
            model_name="composerremote",
            name="remote_ptr",
            field=models.OneToOneField(
                auto_created=True,
                on_delete=django.db.models.deletion.CASCADE,
                parent_link=True,
                primary_key=True,
                serialize=False,
                to="core.remote",
            ),
        ),
        migrations.AlterField(
            model_name="composerrepository",
            name="repository_ptr",
            field=models.OneToOneField(
                auto_created=True,
                on_delete=django.db.models.deletion.CASCADE,
                parent_link=True,
                primary_key=True,
                serialize=False,
                to="core.repository",
            ),
        ),
    ]
