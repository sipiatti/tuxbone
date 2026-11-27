#!/usr/bin/python3
"""Launcher installed as /usr/bin/tuxbone by the Debian package."""
import sys

sys.path.insert(0, "/usr/share/tuxbone")

from tuxbone.app import main  # noqa: E402

sys.exit(main())
