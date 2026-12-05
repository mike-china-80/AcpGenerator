"""``python -m achat``: the same entry point as the installed console script."""

import sys

from . import cli

if __name__ == "__main__":
    sys.exit(cli.main())
