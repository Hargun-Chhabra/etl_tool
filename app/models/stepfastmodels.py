from pydantic import BaseModel
from typing import Any
class SClient(BaseModel):
    client_id: str
class Fetch_conf(BaseModel):
    client_id: str
    conf_name: str