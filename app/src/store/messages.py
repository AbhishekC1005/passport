from datetime import datetime
from database.tp_mongodb import TpMongoDB


class Messages:
    def __init__(self):
        tp_mongodb = TpMongoDB()
        self.messages_collection = tp_mongodb.get_mongodb_collection("messages")

    def store_messages(self, message, thread_id, persona_id=None, persona=None):
        self.messages_collection.insert_one({"thread_id": thread_id, "received_on": datetime.now(), "personaId": persona_id, "persona": persona, "content": message})

    def fetch_messages(self, thread_id):
        return list(self.messages_collection.find({"thread_id": thread_id}))
