from config import tp_config, vaulted_config
from pymongo import MongoClient, WriteConcern


# Remove the port from the mongodb+srv connection string
mongo_client = MongoClient(f'mongodb+srv://{tp_config["MONGO_DB"]["USER"]}:{vaulted_config["TP-SM-PS-MONGO"]}@{tp_config["MONGO_DB"]["HOST"]}/?retryWrites=true&w=majority&appName={tp_config["MONGO_DB"]["APP_NAME"]}&ssl=true&tlsallowinvalidcertificates=true')

db = mongo_client[tp_config["MONGO_DB"]["DB_NAME"]]

class TpMongoDB:

    def get_mongodb_collection(self, collection_name):

        collection = db.get_collection(collection_name)

        return collection
