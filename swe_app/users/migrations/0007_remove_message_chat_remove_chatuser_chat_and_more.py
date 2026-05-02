# users/migrations/0007_delete_chat_models_safe.py
from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('users', '0006_message_is_task'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],  # Do not delete the tables in DB
            state_operations=[
                migrations.RemoveField(
                    model_name='message',
                    name='chat',
                ),
                migrations.RemoveField(
                    model_name='chatuser',
                    name='chat',
                ),
                migrations.AlterUniqueTogether(
                    name='chatuser',
                    unique_together=None,
                ),
                migrations.RemoveField(
                    model_name='chatuser',
                    name='user',
                ),
                migrations.RemoveField(
                    model_name='message',
                    name='sender',
                ),
                migrations.DeleteModel(
                    name='Chat',
                ),
                migrations.DeleteModel(
                    name='ChatUser',
                ),
                migrations.DeleteModel(
                    name='Message',
                ),
            ],
        ),
    ]