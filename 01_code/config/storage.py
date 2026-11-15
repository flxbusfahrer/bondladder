"""Static files with a version in the URL (cache busting).

Django's development server sends no caching rules for static files, so browsers reuse an old
site.css or script after a change. Appending the file's modification time (?v=…) gives every
changed file a new URL, so the browser always fetches the current version.
"""
import os

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import StaticFilesStorage


class VersionedStaticStorage(StaticFilesStorage):
    def url(self, name):
        url = super().url(name)
        path = finders.find(name)
        if not path:
            return url
        return f"{url}?v={int(os.path.getmtime(path))}"
