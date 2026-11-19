import functools
import logging
import time

log = logging.getLogger(__name__)


def retry(max_attempts: int = 3, base_delay: float = 1.0):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:  # noqa: BLE001
                    last_exc = exc
                    log.warning("attempt %d/%d failed: %s", attempt, max_attempts, exc)
                    if attempt < max_attempts:
                        time.sleep(base_delay * 2 ** (attempt - 1))
            raise last_exc
        return wrapper
    return decorator
