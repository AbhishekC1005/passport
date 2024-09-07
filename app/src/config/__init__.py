import pathlib
import tomli
from os import getenv
from loguru import logger

env_name = getenv("TP_ENV", default="LOCAL")

if env_name == "LOCAL":
    file_name = "config.local.toml"
elif env_name == "DEV":
    file_name = "config.dev.toml"
elif env_name == "PROD":
    file_name = "config.toml"

logger.info(f"Loading config file: {file_name}")

path = pathlib.Path(__file__).parent / file_name

try:
    with path.open(mode="rb") as file:
        tp_config = tomli.load(file)
except tomli.TOMLDecodeError as e:
    logger.error(f"Error loading config file: {e}")
    tp_config = {}
