import logging
import sys

_PLAIN_FMT = "%(asctime)s  %(levelname)-8s  %(name)s  %(message)s"
_JSON_FMT = (
    '{"time":"%(asctime)s","level":"%(levelname)s",'
    '"logger":"%(name)s","message":"%(message)s"}'
)
_DATE_FMT = "%Y-%m-%dT%H:%M:%S"


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def configure(level: str = "WARNING", json_format: bool = False) -> None:
    """Configure the intellicore package logger.

    Call once at application startup (CLI entry point or app bootstrap).
    Library code never calls this — it only calls get_logger().
    """
    fmt = _JSON_FMT if json_format else _PLAIN_FMT
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(fmt, datefmt=_DATE_FMT))

    pkg = logging.getLogger("app.intellicore")
    pkg.handlers.clear()
    pkg.addHandler(handler)
    pkg.setLevel(getattr(logging, level.upper(), logging.WARNING))
    pkg.propagate = False
