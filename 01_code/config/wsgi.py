"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os
import sys
from pathlib import Path

# Vercel imports this file from the repository root, so 01_code/ (where the `config` package and the apps live)
# isn't on the import path. Add it, like run.py does.
CODE_DIR = str(Path(__file__).resolve().parent.parent)
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

from django.core.wsgi import get_wsgi_application  # noqa: E402

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
app = application  # name some WSGI hosts look for
