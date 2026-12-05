from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("portfolio", "0004_flow_images")]

    operations = [
        migrations.CreateModel(
            name="StoredAsset",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(db_index=True, max_length=255, unique=True)),
                ("data", models.BinaryField()),
                ("content_type", models.CharField(default="application/octet-stream", max_length=150)),
                ("size", models.PositiveBigIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
