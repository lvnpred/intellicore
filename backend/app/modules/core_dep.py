from functools import lru_cache

from app.intellicore import IntelliCore, build_default_core


@lru_cache(maxsize=1)
def get_core() -> IntelliCore:
    """Return the shared IntelliCore singleton (built once, cached for app lifetime)."""
    return build_default_core()
