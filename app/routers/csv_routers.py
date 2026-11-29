


from fastapi import FastAPI, UploadFile, File, Form, HTTPException, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from app.utils.csvutils import csv_json, csv_filesave, csv_filelist, extract_kaggle_csv
from app.processors.csv_processors import process_info
from app.models.fastmodels import Client, Fetch_file, Process_file, kaggle_file_extract
import json

csv_router = APIRouter(prefix="/csv", tags=["CSV"])


@csv_router.post("/upload")
async def upload_file(file: UploadFile = File(...), client_id: int = Form(..., alias="clientid")):
    await csv_filesave(file, client_id)
    return {
        "filename": file.filename,
        "content_type": file.content_type
    }


@csv_router.post("/list")
async def list_files(client: Client):
    client_dict = client.model_dump()
    client_id = client_dict["client_id"]
    json_str = csv_filelist(client_id)
    return {json_str}


@csv_router.post("/preview")
async def preview_file(file_fetch: Fetch_file):
    file_data = file_fetch.model_dump()
    client_id = file_data["client_id"]
    file_name = file_data["file_name"]
    json_str = await csv_json(client_id, file_name)
    return {json_str}


@csv_router.post("/process")
async def process_file(file_fetch: Process_file):
    file_data = file_fetch.model_dump()
    client_id = file_data["client_id"]
    file_name = file_data["file_name"]
    steps = file_data["steps"]

    flag, result = await process_info(client_id, file_name, steps)

    if flag:
        return {"status": "success", "data": result}
    else:
        raise HTTPException(status_code=500, detail="Something went wrong with operations")


@csv_router.post("/kagglecsv")
async def extract_kaggle_csvs(file: kaggle_file_extract):
    file_data = file.model_dump()
    client_id = file_data["client_id"]
    dataset_str=file_data["data_set_str"]
    flag, result = await extract_kaggle_csv(client_id,dataset_str)
    file_data=result["file_data"]

    if flag:
        return {"status": "success",  "dataset_name": dataset_str,"file_data":file_data}
    else:
        raise HTTPException(status_code=500, detail=f"Something went wrong with operations {json.dumps(result)}")
    

