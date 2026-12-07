"""``python -m achat_web``: the module entry point beside the console script.

The console script ``achat-web`` and this module reach the same ``main``, so the
two entry points cannot drift (plan section 6.4 ``DEV-WEB-2``: the token
``achat`` belongs to the monitoring CLI and this component ships as
``achat-web``).
"""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
