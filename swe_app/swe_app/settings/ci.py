# Source / AI Citation
# Description: CI settings for GitHub Actions — PostgreSQL config, no S3
# AI Use: Generated with Claude (Anthropic) on 2026-04-22.
#   Prompt: "Create a Django CI settings file for GitHub Actions using PostgreSQL."
# Notes: Credentials match the postgres service container defined in django.yml.

from . import *

DEBUG = True
SECRET_KEY = 'ci-testing-secret-key'
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'github_actions',
        'USER': 'postgres',
        'PASSWORD': 'postgres',
        'HOST': '127.0.0.1',
        'PORT': '5432',
    }
}

# Use local file storage in CI (no S3)
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}

GOOGLE_CLIENT_ID = 'ci-placeholder'
GOOGLE_CLIENT_SECRET = 'ci-placeholder'
GOOGLE_REDIRECT_URI = 'http://localhost/account/google/callback/'
