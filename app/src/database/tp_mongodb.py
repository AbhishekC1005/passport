from config import tp_config
from pymongo import MongoClient


class TpMongoDB:

    def get_mongodb_collection(self, collection_name):

        uri = tp_config["MONGO_DB"]["URI"]
        client = MongoClient(uri)
        db = client["tenancypassport"]
        collection = db.get_collection(collection_name)

        return collection

