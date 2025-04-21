from typing import List, Dict, Any
from langchain_core.messages import BaseMessage

from states.issue_state import IssueState


class AgentState:
    messages: List[BaseMessage]
    next_step: IssueState
    context: str