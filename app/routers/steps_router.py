
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from app.utils.steputils import steps_list, conf_json
from app.processors.csv_processors import process_info
from app.models.stepfastmodels import SClient,Fetch_conf
import json

steps_router = APIRouter(prefix="/steps", tags=["CONF"])

@steps_router.post("/list")
async def list_files(client: SClient):
    client_dict = client.model_dump()
    client_id = client_dict["client_id"]
    json_str = steps_list(client_id)
    return {json_str}


@steps_router.post("/preview")
async def preview_file(file_fetch: Fetch_conf):
    file_data = file_fetch.model_dump()
    client_id = file_data["client_id"]
    conf_name = file_data["conf_name"]
    json_str = await conf_json(client_id, conf_name)
    return json_str
