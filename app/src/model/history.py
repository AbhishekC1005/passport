from typing import List, Optional

from pydantic import BaseModel


class History:
    summary: Optional[str] = " "
    messages: Optional[List] = None


