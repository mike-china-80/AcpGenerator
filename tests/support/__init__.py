"""Test support. Importing it fixes the host facts a result must not depend on."""

from . import hermetic

hermetic.install()
