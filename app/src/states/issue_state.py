from enum import Enum


class IssueState(str, Enum):
    GENERAL = "general"
    ADDRESS = "address"
    DATES = "dates"
    DESCRIPTION = "description"
    COMPLETE = "complete"
