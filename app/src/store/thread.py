from datetime import datetime
from database.tp_mongodb import TpMongoDB
from model.message_analysis_response import AnalysisResponse


class Thread:
    def __init__(self):
        tp_mongodb = TpMongoDB()
        self.thread_collection = tp_mongodb.get_mongodb_collection("thread")

    def store_thread(self, thread_id, entity, entity_id, category = None):
        self.thread_collection.update_one(
            {"thread_id": thread_id},
            {"$set": {"raised_on": datetime.now(), "issue_category": category, "entity": entity, "entity_id": entity_id}},
            upsert=True
        )

    def store_analysis(self, thread_id, analysis: AnalysisResponse):
        self.thread_collection.update_one(
            {"thread_id": thread_id},
            {"$set": {"analysis": analysis.model_dump()}}
        )

    def get_analysis(self, thread_id):
        thread = self.thread_collection.find_one({"thread_id": thread_id})
        return thread.get("analysis") if thread else None

    def get_thread_id(self, entity, entity_id):
        thread = self.thread_collection.find_one({"entity": entity, "entity_id": entity_id})
        return thread.get("thread_id") if thread else None