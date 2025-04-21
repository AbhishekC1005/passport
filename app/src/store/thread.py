from datetime import datetime
from database.tp_mongodb import TpMongoDB


class Thread:
    def __init__(self):
        tp_mongodb = TpMongoDB()
        self.thread_collection = tp_mongodb.get_mongodb_collection("thread")

    def store_thread(self, thread_id, category = None):
        self.thread_collection.update_one(
            {"threadId": thread_id},
            {"$set": {"raised_on": datetime.now(), "issue_category": category}},
            upsert=True
        )
