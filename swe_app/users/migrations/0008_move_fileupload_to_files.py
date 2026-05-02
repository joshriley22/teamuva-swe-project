from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0007_remove_message_chat_remove_chatuser_chat_and_more'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],  # Keep the table in DB, do not drop it
            state_operations=[
                migrations.DeleteModel(
                    name='FileUpload',
                ),
            ],
        ),
    ]
