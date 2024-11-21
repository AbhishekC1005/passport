from datetime import datetime
from database.tp_mongodb import TpMongoDB


class Messages:
    def __init__(self):
        tp_mongodb = TpMongoDB()
        self.messages_collection = tp_mongodb.get_mongodb_collection("messages")

    def store_messages(self, message, thread_id, entity_id, persona):

        self.messages_collection.update_one(
            {"threadId": thread_id},
            {"$push": {"messages": {"received_on": datetime.now(), "entityId": entity_id, "persona": persona, "role": message["role"], "content": message["content"]}}},
            upsert=True
        )