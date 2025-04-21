from database.tp_mongodb import TpMongoDB


class Summary:
    def __init__(self):
        tp_mongodb = TpMongoDB()
        self.summary_collection = tp_mongodb.get_mongodb_collection("summary")

    def fetch_summary(self, thread_id: str):
        return self.summary_collection.find_one({"thread_id": thread_id}, {"summary": 1, "_id": 0})
