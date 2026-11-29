from pydantic import BaseModel
from typing import Any
class Client(BaseModel):
    client_id: str

class Fetch_file(BaseModel):
    client_id: str
    file_name: str


class Step(BaseModel):
    step_id: int
    columns: list[str]
    operation: dict[str, Any]
    depends_on: list[int]

class Process_file(BaseModel):
    client_id: str
    file_name: str
    steps: list[Step]

class kaggle_file_extract(BaseModel):
    client_id: str
    data_set_str: str