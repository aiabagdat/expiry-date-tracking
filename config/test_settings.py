"""Settings of the test suite: no real key and no redirect to HTTPS."""
import os

os.environ["DEBUG"] = "1"

from .settings import *  # noqa: E402, F403
