from llm.create_issue_processor import CreateIssueProcessor
from llm.summary_and_message_processor import SummaryMessageProcessor
from model.chat_request import ChatRequest
from store.messages import Messages
from store.thread import Thread
from store.summary import Summary
from loguru import logger
from uuid_extensions import uuid7str


class ChatProcessor:
    def __init__(self):
        self.create_issue_processor = CreateIssueProcessor()
        self.summary = Summary()
        self.summary_processor = SummaryMessageProcessor()
        self.thread_store = Thread()
        self.messages_store = Messages()

    def chat(self, chat_request: ChatRequest):
        try:
            if chat_request.thread_id is None:
                logger.info("Creating a new thread")
                chat_request.thread_id = uuid7str()
                response = self.run_issue_agent(message=chat_request.user_message, thread_id=chat_request.thread_id,
                                                persona=chat_request.persona, persona_id=chat_request.persona_id)
                self.thread_store.store_thread(chat_request.thread_id)
            else:
                unsummarized_messages = "RECENT MESSAGES:\n\n"
                summary = "SUMMARY OF OLDER COVERSATION:\n\n"
                try:
                    history = self.summary_processor.fetch_history(chat_request.thread_id)
                    summary = history.summary
                    try:
                        for msg in history.messages:
                            unsummarized_messages += msg + "\n"
                    except Exception as e:
                        logger.warning(f"Fetched 0 messages for threadId {chat_request.thread_id}. ERROR: {e}")
                except Exception as e:
                    logger.error(f"Failed to fetch history for threadId {chat_request.thread_id}. ERROR: {e}")
                response = self.run_issue_agent(message=chat_request.user_message, thread_id=chat_request.thread_id,
                                                persona=chat_request.persona, persona_id=chat_request.persona_id,
                                                context=summary + unsummarized_messages)

                logger.info(summary)
                logger.info(unsummarized_messages)

            return response
        except Exception as e:
            logger.error(f"Error processing chat request with threadId {chat_request.thread_id}. ERROR: {e}")

    def run_issue_agent(self, message: str, thread_id, persona: str = None, persona_id: str = None,
                        context: str = " ") -> str:

        self.messages_store.store_messages(message=message, thread_id=thread_id, persona=persona,
                                           persona_id=persona_id)
        response = self.create_issue_processor.analyze_message(message, context)
        self.messages_store.store_messages(response, thread_id, persona="BOT")
        return response
