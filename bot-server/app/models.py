from typing import Any, Dict
from pydantic import BaseModel, Field, RootModel


class MessageRequest(BaseModel):
    input: str = Field(..., min_length=1)


class MessageResponse(RootModel[Dict[str, Any]]):
    pass