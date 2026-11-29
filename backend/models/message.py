from pydantic import BaseModel
from typing import List

class MessageCreate(BaseModel): 
    theme: str
    message: str
    receiver_id: int

class MessageView(BaseModel):
    id: int
    theme: str
    message: str
    sender_id: int
    receiver_id: int
