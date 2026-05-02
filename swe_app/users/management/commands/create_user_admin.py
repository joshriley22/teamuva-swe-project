# Source / AI Citation
# Description: Management command to create a User Administrator account from the command line
# AI Use: Generated with Claude (Anthropic) on 2026-04-14.
#   Prompt: "Create a Django management command to create a user_admin account from the command line, do not assign them to a CIO by default."
# Notes: Modified to include username/email uniqueness checks and match project user model.

from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from users.models import User


class Command(BaseCommand):
    help = 'Create a User Administrator account directly from the command line.'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Username for the new User Administrator')
        parser.add_argument('email', type=str, help='Email address for the new User Administrator')
        parser.add_argument('password', type=str, help='Password for the new User Administrator')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']

        if User.objects.filter(username=username).exists():
            self.stderr.write(self.style.ERROR(f'A user with username "{username}" already exists.'))
            return

        if User.objects.filter(email=email).exists():
            self.stderr.write(self.style.ERROR(f'A user with email "{email}" already exists.'))
            return

        user = User(
            username=username,
            email=email,
            status='user_admin',
            cio=None,
        )
        user.password = make_password(password)
        user.save()

        self.stdout.write(self.style.SUCCESS(f'User Administrator "{username}" created successfully.'))
