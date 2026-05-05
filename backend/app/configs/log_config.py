import logging
import sys

from loguru import logger


class _InterceptHandler(logging.Handler):
    """Forwards stdlib logging records (e.g. from IntelliCore) into loguru."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame, depth = sys._getframe(6), 6
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


def configure_logging(level: str = "INFO") -> None:
    """Configure loguru and route all stdlib logging through it."""
    logger.remove()
    logger.add(
        sys.stdout,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        level=level,
        colorize=True,
        enqueue=True,
    )

    # Intercept stdlib loggers so IntelliCore + uvicorn logs appear in loguru
    logging.basicConfig(handlers=[_InterceptHandler()], level=0, force=True)
    for name in ("intellicore", "uvicorn", "uvicorn.error", "fastapi"):
        log = logging.getLogger(name)
        log.handlers = [_InterceptHandler()]
        log.propagate = False
