import logging


def get_logger(name: str) -> logging.Logger:
    """Formatting/level live in pytest.ini (log_cli); one handler = no duplicate lines under xdist."""
    return logging.getLogger(name)
