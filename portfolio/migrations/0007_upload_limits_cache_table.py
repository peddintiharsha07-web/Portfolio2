from django.core.management import call_command
from django.db import migrations, models

import portfolio.validators


def create_cache_table(apps, schema_editor):
    """Create the PostgreSQL cache table used for login lock-out (idempotent: skipped if it exists)."""
    call_command("createcachetable", "django_cache", database=schema_editor.connection.alias, verbosity=0)


class Migration(migrations.Migration):

    dependencies = [
        ("portfolio", "0006_contactmessage_sitesettings_logo_image_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="project",
            name="flow_image",
            field=models.ImageField(blank=True, help_text="Optional. Upload a complete user-flow diagram (PNG/JPG/WebP, max 4 MB).", upload_to="projects/flow/", validators=[portfolio.validators.validate_image_size], verbose_name="User flow diagram image"),
        ),
        migrations.AlterField(
            model_name="projectflowstep",
            name="image",
            field=models.ImageField(blank=True, help_text="Optional screenshot / wireframe shown inside this step (max 4 MB).", upload_to="projects/flow/", validators=[portfolio.validators.validate_image_size], verbose_name="Screen image"),
        ),
        migrations.RunPython(create_cache_table, migrations.RunPython.noop),
    ]
