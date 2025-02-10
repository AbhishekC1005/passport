from config import tp_config, vaulted_config
from pymongo import MongoClient


class TpMongoDB:

    def get_mongodb_collection(self, collection_name):
        # host = tp_config["MONGO_DB"]["HOST"]
        # port = tp_config["MONGO_DB"]["PORT"]
        # user = tp_config["MONGO_DB"]["USER"]
        # password = vaulted_config["TP-SM-PS-MONGO"]
        # replica_set = tp_config["MONGO_DB"]["REPLICA_SET"]
        # auth_db = tp_config["MONGO_DB"]["AUTH_DB"]
        # retry_writes = tp_config["MONGO_DB"]["RETRY_WRITES"]
        # retry_reads = tp_config["MONGO_DB"]["RETRY_READS"]
        # write_concern = tp_config["MONGO_DB"]["WRITE_CONCERN"]
        # app_name = tp_config["MONGO_DB"]["APP_NAME"]

        # client = MongoClient(
        #     host=host,
        #     port=port,
        #     username=user,
        #     password=password,
        #     replicaSet=replica_set,
        #     authSource=auth_db,
        #     retryWrites=retry_writes,
        #     retryReads=retry_reads,
        #     w=write_concern,
        #     appname=app_name
        # )

        uri = tp_config["MONGO_DB"]["URI"]
        client = MongoClient(uri)
        db = client["tenancypassport"]
        collection = db.get_collection(collection_name)

        # db = client[tp_config["MONGO_DB"]["DB_NAME"]]
        # collection = db.get_collection(collection_name)

        return collection
