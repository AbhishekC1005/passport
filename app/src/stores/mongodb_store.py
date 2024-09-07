from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection
from config import tp_config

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
            replicaset=tp_config["MONGO_DB"]["REPLICA_SET"],
            authSource=tp_config["MONGO_DB"]["AUTH_SOURCE"],
            authMechanism="SCRAM-SHA-256",
            tls=True
        )
        self.db = self.client[tp_config["MONGO_DB"]["DB_NAME"]]
        self.collection = self.db[tp_config["MONGO_DB"]["COLLECTION_NAME"]]
