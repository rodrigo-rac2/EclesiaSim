"""Location of the cache folder, where the third-party code stays (outside the repository)."""
import os

CACHE = os.environ.get("ECLESIASIM_CACHE", os.path.expanduser("~/eclesiasim-other-simulators"))


def stop_requested():
    return os.path.exists(os.path.join(CACHE, "STOP"))
