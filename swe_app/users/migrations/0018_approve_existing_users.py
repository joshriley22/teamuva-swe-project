# Source / AI Citation
# Description: Data migration that grandfathers existing active users into the new approval flow
#   so the freshly-added is_approved field doesn't lock everyone out on deploy
# AI Use: Generated with Claude (Anthropic) on 2026-04-27.
#   Prompt: "Write a Django data migration that sets is_approved=True for all existing active users
#     after the field is added, so the approval gate only applies to new signups going forward."
# Notes: RunPython with a reverse function that flips everyone back to is_approved=False so the
#   migration is reversible during local testing.

from django.db import migrations


def approve_existing(apps, schema_editor):
    User = apps.get_model('users', 'User')
    User.objects.filter(is_active=True).update(is_approved=True)


def unapprove_all(apps, schema_editor):
    User = apps.get_model('users', 'User')
    User.objects.update(is_approved=False)


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0017_user_is_approved'),
    ]

    operations = [
        migrations.RunPython(approve_existing, unapprove_all),
    ]
