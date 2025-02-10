from config import tp_config
from database.tp_mongodb import TpMongoDB
from llm.tp_openai import TpOpenAI
from model.summary_response import SummaryResponse
from model.thread import Thread
from prompt.create_issue_helper import CreateIssueHelper
from prompt.prompt_helper import PromptHelper
from loguru import logger
from datetime import datetime
from fastapi import HTTPException


class SummaryProcessor:

    def __init__(self):
        self.prompt_helper = PromptHelper()
        tp_openai = TpOpenAI()
        self.client = tp_openai.get_openai_client()
        tp_mongodb = TpMongoDB()
        self.messages = tp_mongodb.get_mongodb_collection("messages")
        self.create_issue_helper = CreateIssueHelper()
        self.summary = tp_mongodb.get_mongodb_collection("summary")
        self.thread = tp_mongodb.get_mongodb_collection("thread")

    def summarize_thread(self, threadId) -> SummaryResponse:

        chat_history = ""

        result = self.messages.find_one(
            {"threadId": str(threadId)},
            {"messages.role": 1, "messages.content": 1, "_id": 0}
        )

        if result:
            messages = result.get("messages", [])
            for message in messages:
                chat_history += f"Role: {message['role']}, Content: {message['content']}"

        messages = [
            {"role": "system", "content": self.create_issue_helper.get_summary_prompt()},
            {"role": "system", "content": self.prompt_helper.get_sys_guard()},
            {"role": "user", "content": chat_history}
        ]

        completion = self.client.beta.chat.completions.parse(
            model=tp_config["OPENAI"]["MODEL"],
            messages=messages,
            response_format=SummaryResponse
        )

        summary_response = completion.choices[0].message.parsed

        self.summary.update_one({"threadId": str(threadId)},
            {"$set": {"summary": summary_response.summary, "summarised_on": datetime.now()}}, upsert=True)

        return summary_response

    def fetch_summary(self, thread_id) -> SummaryResponse:

        summary = self.summary.find_one({"threadId": thread_id})
        if summary:
            return summary
        else:
            logger.error(f"Summary not found for thread: {thread_id}")
            raise HTTPException(status_code=404, detail="Summary not found")

    def fetch_history(self, thread_id):
        thread = self.thread.find_one({"threadId": thread_id})
        summary = self.summary.find_one({"threadId": thread_id})

        history = {}

        if thread:
            raised_on: datetime = thread.get("raised_on")
            logger.info(raised_on)
        else:
            logger.info(f"Thread {thread_id} not found")

        summarised_on = datetime.min
        if summary:
            summarised_on: datetime = summary.get("summarised_on")
            logger.info(summarised_on)
            history["summary"] = summary.get("summary")
        else:
            logger.info(f"Summary for {thread_id} not found")

        result = self.messages.aggregate([
            {
                "$match": {
                    "threadId": str(thread_id),
                    "messages.received_on": {"$gt": summarised_on}
                }
            },
            {
                "$project": {
                    "messages": {
                        "$filter": {
                            "input": "$messages",
                            "as": "message",
                            "cond": {"$gt": ["$$message.received_on", summarised_on]}
                        }
                    },
                    "_id": 0
                }
            }
        ])

        for doc in result:
            history["messages"] = doc.get("messages", []) if result else []

        return history
