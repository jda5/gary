from typing import Literal, Union
from pydantic import BaseModel, Field
from datetime import datetime


class Register(BaseModel):
    type: Literal['register'] = "register"
    name: str


class ChatMessage(BaseModel):
    type: Literal['chat_message'] = "chat_message"
    from_: str
    to: str
    sent_at: datetime
    message: str


class Envelope(BaseModel):
    data: Union[ChatMessage, Register] = Field(discriminator='type')
    