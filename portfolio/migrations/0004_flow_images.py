import portfolio.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('portfolio', '0003_project_showcase'),
    ]

    operations = [
        migrations.AddField(
            model_name='project',
            name='flow_image',
            field=models.ImageField(blank=True, help_text='Optional. Upload a complete user-flow diagram (PNG/JPG/WebP, max 5 MB).', upload_to='projects/flow/', validators=[portfolio.validators.validate_image_size], verbose_name='User flow diagram image'),
        ),
        migrations.AddField(
            model_name='projectflowstep',
            name='image',
            field=models.ImageField(blank=True, help_text='Optional screenshot / wireframe shown inside this step (max 5 MB).', upload_to='projects/flow/', validators=[portfolio.validators.validate_image_size], verbose_name='Screen image'),
        ),
    ]
