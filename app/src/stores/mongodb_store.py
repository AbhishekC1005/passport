from importlib.metadata import pass_none

from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection
from config import tp_config, vaulted_config


class MongoStore:
    client : MongoClient = None
    db : Database = None
    collection : Collection = None

    def __init__(self, db_name: str, collection_name: str):
        self.establish_connection()

    def establish_connection(self):
        self.client = MongoClient(
            host=tp_config["MONGO_DB"]["HOST"],
            port=tp_config["MONGO_DB"]["PORT"],
            username=tp_config["MONGO_DB"]["USER"],
            password=vaulted_config["TP-SM-PS-MONGO"],
            replicaset=tp_config["MONGO_DB"]["REPLICA_SET"],
            authSource=tp_config["MONGO_DB"]["AUTH_DB"],
            authMechanism="SCRAM-SHA-256",
            appname=tp_config["MONGO_DB"]["APP_NAME"],
            retryWrites=tp_config["MONGO_DB"]["RETRY_WRITES"],
            retryReads=tp_config["MONGO_DB"]["RETRY_READS"],
            writeConcern=tp_config["MONGO_DB"]["WRITE_CONCERN"],
            tls=True,
            # tlsAllowInvalidCertificates=True
        )
        self.db = self.client[tp_config["MONGO_DB"]["DB_NAME"]]

        self.collection = self.db[tp_config["MONGO_DB"]["COLLECTION_NAME"]]



    def close_connection(self):
        self.client.close()
        self.client = None
        self.db = None
        self.collection = None
