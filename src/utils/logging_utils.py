"""Keep HTTP bodies and chat content out of pipeline logs."""
import logging


def configure():
    logging.basicConfig(level=logging.INFO,format="%(levelname)s %(message)s")
    for name in ("httpx","httpcore","openai"):
        logging.getLogger(name).setLevel(logging.WARNING)
