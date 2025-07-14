import json
import pathlib
import tomli
from os import getenv
from loguru import logger

env_name = getenv("TP_ENV", default="LOCAL")

# Define the path to the static folder
static_path = pathlib.Path(__file__).parent.parent / "static"

# Load certificates from the static folder
cert_path = static_path / "cert.pem"
key_path = static_path / "key.pem"

vaulted_file_name = "vaulted.toml"
gcp_sa_key_name = "json-tp-sm-tp-gcp-sa-key.json"

if env_name == "LOCAL":
    file_name = "config.local.toml"
    vaulted_file_name = "vaulted.local.toml"
    # cert_path = "certs/cert.pem"
    # key_path = "certs/privkey.pem"
elif env_name == "DEV":
    file_name = "config.dev.toml"
    cert_path = "/certs/cert.pem"
    key_path = "/certs/privkey.pem"
elif env_name == "PROD":
    file_name = "config.toml"
    cert_path = "/home/ec2-user/certs/cert.pem"
    key_path = "/home/ec2-user/certs/privkey.pem"

logger.info(f"Loading config file: {file_name}")

config_path = pathlib.Path(__file__).parent / file_name

vaulted_config_path = pathlib.Path(__file__).parent / vaulted_file_name

gcp_sa_key_path = pathlib.Path(__file__).parent / gcp_sa_key_name

try:
    with config_path.open(mode="rb") as file:
        tp_config = tomli.load(file)
    with vaulted_config_path.open(mode="rb") as file:
        vaulted_config = tomli.load(file)
    with gcp_sa_key_path.open(mode="r") as file:
        gcp_sa_key = json.load(file)
except tomli.TOMLDecodeError as e:
    logger.error(f"Error loading config file: {e}")
    tp_config = {}
except json.JSONDecodeError as e:
    logger.error(f"Error loading json file: {e}")
    gcp_sa_key = {}


logger.info(f"Certificate path: {cert_path}")
logger.info(f"Key path: {key_path}")
