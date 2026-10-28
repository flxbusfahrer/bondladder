#!/bin/bash
# Zinstreppe launcher for macOS: double-click to start the local demo.
# Finds Python 3.12+ and hands over to 01_code/bootstrap.py.
cd "$(dirname "$0")/.." || exit 1

for candidate in python3.14 python3.13 python3.12 \
    /opt/homebrew/bin/python3.14 /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.12 \
    /usr/local/bin/python3.14 /usr/local/bin/python3.13 /usr/local/bin/python3.12 \
    /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 \
    /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 \
    /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 \
    python3; do
    if command -v "$candidate" >/dev/null 2>&1 &&
        "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' >/dev/null 2>&1; then
        exec "$candidate" 01_code/bootstrap.py
    fi
done

echo "Python 3.12 or newer was not found."
echo "Install it from https://www.python.org/downloads/ and double-click this file again."
read -r -p "Press Enter to close..."
exit 1
