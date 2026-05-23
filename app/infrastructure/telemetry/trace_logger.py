import logging

logger = logging.getLogger("tax_agent.trace")


def log_episode_event(event: str, payload: dict) -> None:
    logger.info("event=%s payload=%s", event, payload)
