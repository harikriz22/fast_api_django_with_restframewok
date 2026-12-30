# Starts Django inside the FastAPI app, so we can use the Django models.
# main.py imports this file FIRST, before anything that uses a model.

import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()
