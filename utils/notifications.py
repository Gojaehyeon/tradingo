import logging

logger = logging.getLogger("tradingo.notifications")


def notify(message: str, level: str = "info") -> None:
    getattr(logger, level, logger.info)(f"[NOTIFY] {message}")
