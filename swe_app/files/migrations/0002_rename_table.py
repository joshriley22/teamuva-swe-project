from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('files', '0001_initial'),
    ]

    operations = [
        migrations.AlterModelTable(
            name='FileUpload',
            table=None,  # None = use the default Django name (files_fileupload)
        ),
    ]
