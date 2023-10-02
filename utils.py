import logging
import yaml
from pathlib import Path

logger = logging.getLogger(__name__)


def load_config(path: str):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Config {path} not found")
    with p.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logging(debug: bool = False, out: str = "sha_rmt.log"):
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logger = logging.getLogger()
    fh = logging.FileHandler(out)
    fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logger.addHandler(fh)
    return logger
