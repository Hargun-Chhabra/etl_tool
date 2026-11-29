---\nFile: app\kagglecsvs.py\n---\nimport pandas as pd
from kaggle.api.kaggle_api_extended import KaggleApi
import tempfile
import os
from zip import unzip
import shutil



api = KaggleApi()
api.authenticate()
temp_output_path="./test"

def file_fetcher(dataset: str):
    with tempfile.TemporaryDirectory() as tmpdir:
        api.dataset_download_files(
            # "mikhail1681/walmart-sales",
            # "ashyou09/global-budget-allocation-dataset-19362026",
            # "mustafaxgm/classroom-student-engagement-dataset",
            dataset,
            path=tmpdir,
            # path=".",
            unzip=False
        )

        unzip(tmpdir)

        for root,dir,files in os.walk(tmpdir):
            for file in files:
                if(file.endswith(".csv")):
                    os.makedirs(temp_output_path, exist_ok=True)
                    shutil.move(os.path.join(root,file),os.path.join(temp_output_path,file))

                    # os.copy_file_range(os.path.join(root,file),temp_output_path,1)


                
                print(root+"/"+file)





def chunkgen():
    rows_list = []
    
    
    for group in file_fetcher():
        # print(i)
        rows_list.append(group)
        if(len(rows_list)==10):
            yield rows_list
            # print(rows_list)
            rows_list=[]

def processor():
    dic={}
    print(dic.keys())
    for group in chunkgen():
        for i in group:
            store=i["Store"].to_string().split("    ")[1]
            if store in dic.keys() and dic.keys() is not None:
                dic[store]=i
            else:
                dic[store]=i


    return dic
            

        
def load():
    rows_list=processor()
    return rows_list


if __name__=="__main__":
    # print(processor())
    file_fetcher()---\n\n---\nFile: app\main.py\n---\nfrom fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from routers.csv_routers import csv_router
from routers.steps_router import steps_router
# from utils.csvutils import csv_json, csv_filesave,csv_filelist
# from processors.csvprocessors import process_info

# from models.fastmodels import Client,Fetch_file,Process_file

app = FastAPI()

origins = [
    "http://localhost:5173",  # Vite
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(csv_router)
app.include_router(steps_router)
# @app.post("/upload")
# async def upload(file: UploadFile = File(...),client_id: int = Form(..., alias="clientid")):

#     await csv_filesave(file,client_id)
#     return {
#             "filename": file.filename,
#             "content_type": file.content_type
            
#         }


# @app.post("/list")
# async def file_list(client:Client):
#     client_dict = client.model_dump()
#     client_id=client_dict["client_id"]
#     json_str=csv_filelist(client_id)
#     print(json_str)

#     return {
#         json_str
#     }


# @app.post("/preview")
# async def file_list(file_fetch:Fetch_file):
#     file_data = file_fetch.model_dump()
#     client_id=file_data["client_id"]
#     file_name=file_data["file_name"]
#     json_str=await csv_json(client_id,file_name)
#     print(json_str)

#     return {
#         json_str
#     }


# @app.post("/process")
# async def file_list(file_fetch:Process_file):
#     file_data = file_fetch.model_dump()
#     client_id=file_data["client_id"]
#     file_name=file_data["file_name"]
#     steps=file_data["steps"]

    
#     flag,result=await process_info(client_id,file_name,steps)

#     if flag:
#         return {"status": "success", "data": result}
#     else:
#         raise HTTPException(status_code=500, detail="Something went wrong with operations")

    
    




---\n\n---\nFile: app\models\__init__.py\n---\n---\n\n---\nFile: app\models\fastmodels.py\n---\nfrom pydantic import BaseModel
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

class Process_file(BaseModel):
    client_id: str
    file_name: str
    steps: list[Step]

class kaggle_file_extract(BaseModel):
    client_id: str
    data_set_str: str---\n\n---\nFile: app\models\stepfastmodels.py\n---\nfrom pydantic import BaseModel
from typing import Any
class SClient(BaseModel):
    client_id: str
class Fetch_conf(BaseModel):
    client_id: str
    conf_name: str---\n\n---\nFile: app\processors\__init__.py\n---\n---\n\n---\nFile: app\processors\csvprocessors.py\n---\nfrom utils.csvutils import csv,conf_save
import pandas as pd

# async def process_info(client_id,file_name,steps):
#     df=await csv(client_id,file_name)
#     # print(df)
#     # steps.sort(key=lambda step: step['step_id'])
#     sorted_steps = sorted(steps, key=lambda step: step['step_id'])
#     # print(sorted_steps)
#     for i in sorted_steps:
#         if i["operation"]["id"] in ["add_columns","multiply_columns"]:
#             if i["columns"].length <2:
#                 return False,None
#             else:
#                 value_holder=0
#                 if i["operation"]["id"]=="add_columns":
#                     for j in i["columns"]:
#                         value_holder+=df[j]
#                 if i["operation"]["id"]=="multiply_columns":
#                     for j in i["columns"]:
#                         value_holder*=df[j]


#                 return True,value_holder

from utils.csvutils import csv
import pandas as pd

async def process_info(client_id, file_name, steps):
    df = await csv(client_id, file_name)

    sorted_steps = sorted(steps, key=lambda step: step['step_id'])

    for i in sorted_steps:
        operand_type = i["operation"]["id"]
        columns = i["columns"]

        if operand_type == "filter":
            # needs at least 1 column + a condition — placeholder until you add condition/value to step shape
            if len(columns) < 1:
                return False, None
            col = columns[0]
            # example: keep rows where value is not null — replace with real condition later
            df = df[df[col].notna()]

        elif operand_type == "aggregation":
            if len(columns) < 1:
                return False, None
            col = columns[0]
            if not pd.api.types.is_numeric_dtype(df[col]):
                return False, None  # can't sum/avg a non-numeric column
            agg_result = df[col].sum()

        elif operand_type == "drop_columns":
            if len(columns) < 1:
                return False, None
            df = df.drop(columns=columns)

        elif operand_type == "rename_columns":
            if len(columns) < 1:
                return False, None
            # placeholder: needs new names per column once step shape includes them
            rename_map = {col: f"{col}_renamed" for col in columns}
            df = df.rename(columns=rename_map)

        elif operand_type == "group_by":
            if len(columns) < 1:
                return False, None
            # FIX: only sum columns that are actually numeric measures —
            # exclude the group_by key columns themselves, and any known
            # identifier/flag columns that shouldn't be summed
            non_measure_cols = ["Unnamed: 0", "Store", "Holiday_Flag"]
            numeric_cols = df.select_dtypes(include="number").columns
            sum_cols = [
                c for c in numeric_cols
                if c not in columns and c not in non_measure_cols
            ]
            df = df.groupby(columns, as_index=False)[sum_cols].sum()

        elif operand_type == "join":
            # needs another file + key column — placeholder until step shape includes them
            if len(columns) < 1:
                return False, None
            # other_df = await csv(client_id, other_file_name)
            # df = df.merge(other_df, on=columns[0])
            pass

        elif operand_type == "duplicate":
            if len(columns) < 1:
                return False, None
            for col in columns:
                df[f"{col}_copy"] = df[col]

        elif operand_type == "add_columns":
            if len(columns) < 2:
                return False, None
            value_holder = df[columns[0]].copy()
            for j in columns[1:]:
                value_holder += df[j]
            df["_".join(columns) + "_sum"] = value_holder

        elif operand_type == "multiply_columns":
            if len(columns) < 2:
                return False, None
            value_holder = df[columns[0]].copy()
            for j in columns[1:]:
                value_holder *= df[j]
            df["_".join(columns) + "_product"] = value_holder

        elif operand_type == "divide":
            if len(columns) != 2:
                return False, None
            value_holder = df[columns[0]] / df[columns[1]]
            df["_".join(columns) + "_divided"] = value_holder

        elif operand_type == "subtract":
            if len(columns) != 2:
                return False, None
            value_holder = df[columns[0]] - df[columns[1]]
            df["_".join(columns) + "_subtracted"] = value_holder

    # FIX: return actual JSON-able data (list of dicts), not a pre-stringified JSON blob.
    # df.to_json() returns a STRING, and your endpoint was likely wrapping that string
    # again inside {"data": ...} — producing double-encoded JSON, which is why "data"
    # showed up as one giant escaped string instead of a real nested object.
    result = df.to_dict(orient="records")
    await conf_save(file_name,client_id,steps)

    return True, result

---\n\n---\nFile: app\requests\testrequests.py\n---\n# import requests

# url = "http://localhost:8000/csv/kagglecsv"

# payload = {
#     "client_id": "123",
#     "data_set_str": "rouzbeh/stores-dataset"
# }

# response = requests.post(url, json=payload)

# print(response.status_code)
# print(response.json())


import requests

url = "http://localhost:8000/steps/list"

payload = {
    "client_id": "123",
}

response = requests.post(url, json=payload)

print(response.status_code)
print(response.json())


# import asyncio
# import pandas as pd
# import io
# import os
# import json
# from kaggle.api.kaggle_api_extended import KaggleApi
# import tempfile
# from zip import unzip
# import shutil
# from tempfile import SpooledTemporaryFile
# from fastapi import UploadFile
# from utils.csvutils import csv_filesave

# async def test():
#     spooled = SpooledTemporaryFile()
#     spooled.write(b"col1,col2\n1,2\n")
#     spooled.seek(0)
#     upload_file = UploadFile(filename="test333.csv", file=spooled)
#     await csv_filesave(upload_file, client_id=123)

# asyncio.run(test())---\n\n---\nFile: app\requests\zip.py\n---\nimport zipfile
import os 


# def unzip(input_path,output_path):
def unzip(input_path):

    file = [f for f in os.listdir(input_path) if f.endswith(".zip")]
    # print(file)

    for i in file:
        with zipfile.ZipFile(os.path.join(input_path,i)) as f:
            f.extractall(input_path)

    os.remove(os.path.join(input_path,i))
    
---\n\n---\nFile: app\routers\__init__.py\n---\n---\n\n---\nFile: app\routers\csv_routers.py\n---\n# from fastapi import FastAPI, UploadFile, File, Form, HTTPException,APIRouter
# from fastapi.middleware.cors import CORSMiddleware
# from utils.csvutils import csv_json, csv_filesave,csv_filelist
# from processors.csvprocessors import process_info

# from models.fastmodels import Client,Fetch_file,Process_file


# router = APIRouter(prefix="/csv", tags=["CSV"])

# @csv_router.post("/upload")
# async def upload(file: UploadFile = File(...),client_id: int = Form(..., alias="clientid")):

#     await csv_filesave(file,client_id)
#     return {
#             "filename": file.filename,
#             "content_type": file.content_type
            
#         }


# @csv_router.post("/list")
# async def file_list(client:Client):
#     client_dict = client.model_dump()
#     client_id=client_dict["client_id"]
#     json_str=csv_filelist(client_id)
#     print(json_str)

#     return {
#         json_str
#     }


# @csv_router.post("/preview")
# async def file_list(file_fetch:Fetch_file):
#     file_data = file_fetch.model_dump()
#     client_id=file_data["client_id"]
#     file_name=file_data["file_name"]
#     json_str=await csv_json(client_id,file_name)
#     print(json_str)

#     return {
#         json_str
#     }


# @csv_router.post("/process")
# async def file_list(file_fetch:Process_file):
#     file_data = file_fetch.model_dump()
#     client_id=file_data["client_id"]
#     file_name=file_data["file_name"]
#     steps=file_data["steps"]

    
#     flag,result=await process_info(client_id,file_name,steps)

#     if flag:
#         return {"status": "success", "data": result}
#     else:
#         raise HTTPException(status_code=500, detail="Something went wrong with operations")

    
    


from fastapi import FastAPI, UploadFile, File, Form, HTTPException, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from utils.csvutils import csv_json, csv_filesave, csv_filelist, extract_kaggle_csv
from processors.csvprocessors import process_info
from models.fastmodels import Client, Fetch_file, Process_file, kaggle_file_extract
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
    

---\n\n---\nFile: app\routers\steps_router.py\n---\n
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from utils.steputils import steps_list, conf_json
from processors.csvprocessors import process_info
from models.stepfastmodels import SClient,Fetch_conf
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
---\n\n---\nFile: app\utils\__init__.py\n---\n---\n\n---\nFile: app\utils\csvutils.py\n---\nimport pandas as pd
import io
import os
import json
from kaggle.api.kaggle_api_extended import KaggleApi
import tempfile
from zip import unzip
import shutil
from tempfile import SpooledTemporaryFile
from fastapi import UploadFile


# async def csv_filesave(file, client_uid):
#     file_bytes = file.file.read()
#     buffer = io.BytesIO(file_bytes)
#     df = pd.read_csv(buffer)
#     file_name=file.filename.split(".")[0]
#     os.makedirs(str(client_uid), exist_ok=True)
#     df.to_csv(f"./{client_uid}/{file_name}.csv", index=False)

async def csv_filesave(file, client_uid):
    file_bytes = file.file.read()
    buffer = io.BytesIO(file_bytes)
    df = pd.read_csv(buffer)
    file_name = file.filename.split(".")[0]
    os.makedirs(str(client_uid), exist_ok=True)
    df.to_csv(f"./{client_uid}/{file_name}.csv", index=False)


async def csv_json(client_uid,file_name):
    file_name=file_name.split(".")[0]
    df = pd.read_csv(f"./{client_uid}"+"/"+file_name+".csv")
    json_str=df.to_json(orient='records')
    # print(json_str)
    return json_str


async def csv(client_uid,file_name):
    file_name=file_name.split(".")[0]
    df = pd.read_csv(f"./{client_uid}"+"/"+file_name+".csv")

    return df


def csv_filelist(client_uid):
    dic={}
    lis=[]
    for x in os.listdir(f"/home/hargun/pythonstuff/pythonpractice/mini_proj_01/app/{client_uid}"):
        if(x.split(".")[1]=="csv"):
            lis.append(x)

    dic["files"]=lis
    json_str=json.dumps(dic)
    return json_str


async def conf_save(file_name, client_uid,steps):

    os.makedirs(os.path.join(".","conf",str(client_uid)), exist_ok=True)


    with open(f"./conf/{client_uid}/{file_name}.conf","w") as f:
        f.write(json.dumps(steps))


    # df = pd.read_csv(buffer)
    # file_name=file.filename.split(".")[0]
    # os.makedirs(str(client_uid), exist_ok=True)
    # df.to_csv(f"./conf/{client_uid}/{file_name}.csv", index=False)



# async def extract_kaggle_csv(client_id,dataset_str):
#     try:
#         api = KaggleApi()
#         api.authenticate()
#         with tempfile.TemporaryDirectory() as tmpdir:
#             api.dataset_download_files(
#                 dataset_str,
#                 path=tmpdir,
#                 unzip=False
#             )

#             unzip(tmpdir)
        
#             for root,dir,files in os.walk(tmpdir):
#                 for file in files:
#                     if(file.endswith(".csv")):
#                        await csv_filesave(file,client_id)

#         return True,{"message":"Success"}
#     except Exception as e:
#         return False,{"message":f"Unsuccessful:{e}"}


# async def extract_kaggle_csv(client_id, dataset_str):
#     try:
#         api = KaggleApi()
#         api.authenticate()
#         with tempfile.TemporaryDirectory() as tmpdir:
#             api.dataset_download_files(
#                 dataset_str,
#                 path=tmpdir,
#                 unzip=True  # let Kaggle handle extraction
#             )

#             # unzip(tmpdir)

#             for root, dirs, files in os.walk(tmpdir):
#                 for file in files:
#                     if file.endswith(".csv"):
#                         full_path = os.path.join(root, file)

#                         spooled = SpooledTemporaryFile()
#                         with open(full_path, "rb") as f:
#                             spooled.write(f.read())
#                         spooled.seek(0)  # 👈 rewind so .read() starts from the beginning

#                         upload_file = UploadFile(filename=file, file=spooled)
#                         await csv_filesave(upload_file, client_id)

#         return True, {"message": "Success"}
#     except Exception as e:
#         return False, {"message": f"Unsuccessful: {e}"}
        
        

async def extract_kaggle_csv(client_id, dataset_str):
    try:
        api = KaggleApi()
        api.authenticate()
        lis=[]
        with tempfile.TemporaryDirectory() as tmpdir:
            api.dataset_download_files(
                dataset_str,
                path=tmpdir,
                unzip=True
            )

            for root, dirs, files in os.walk(tmpdir):
                for file in files:
                    # print(file)
                    if file.endswith(".csv"):
                        lis.append(file)
                        full_path = os.path.join(root, file)

                        spooled = SpooledTemporaryFile()
                        with open(full_path, "rb") as f:
                            spooled.write(f.read())
                        spooled.seek(0)

                        upload_file = UploadFile(filename=file, file=spooled)
                        upload_file.file.seek(0)  # ensure the object UploadFile actually holds is rewound

                        await csv_filesave(upload_file, client_id)

        return True, {"message": "Success","file_data":json.dumps(lis)}
    except Exception as e:
        return False, {"message": f"Unsuccessful: {e}"}---\n\n---\nFile: app\utils\steputils.py\n---\nimport os
import json
def steps_list(client_uid):
    dic={}
    lis=[]
    for x in os.listdir(f"/home/hargun/pythonstuff/pythonpractice/mini_proj_01/app/conf/{client_uid}"):
        if(x.split(".")[-1]=="conf"):
            conf=x.split(".")[0]
            lis.append(conf)

    dic["conf"]=lis
    json_str=json.dumps(dic)
    return json_str


async def conf_json(client_uid,conf_name):
    # conf_name=file_name.split(".")[0]
    # df = pd.read_csv(f"./{client_uid}"+"/"+file_name+".csv")
    conf=""
    with open(f"./conf/{client_uid}"+"/"+conf_name+".conf","r") as f:
        # json_str=json.dumps(f.read())
        json_str=f.read()
    # print(json_str)
    return json_str---\n\n---\nFile: app\utils\zip.py\n---\nimport zipfile
import os 


# def unzip(input_path,output_path):
def unzip(input_path):

    file = [f for f in os.listdir(input_path) if f.endswith(".zip")]
    # print(file)

    for i in file:
        with zipfile.ZipFile(os.path.join(input_path,i)) as f:
            f.extractall(input_path)

    os.remove(os.path.join(input_path,i))
    
---\n\n---\nFile: app\zip.py\n---\nimport zipfile
import os 


# def unzip(input_path,output_path):
def unzip(input_path):

    file = [f for f in os.listdir(input_path) if f.endswith(".zip")]
    # print(file)

    for i in file:
        with zipfile.ZipFile(os.path.join(input_path,i)) as f:
            f.extractall(input_path)

    os.remove(os.path.join(input_path,i))
    
---\n\n

?? LOGICAL FLOW & UNDERSTANDING OF THE CODEBASE ??

== == OVERALL SYSTEM ARCHITECTURE == ==

This is a FastAPI-based CSV Processing Service with the following flow:
User Request ? FastAPI Router ? Utils (CSV Ops) ? Processors (Business Logic) ? Response

-- == FILE STRUCTURE & PURPOSES =====

1 main.py - Application Entry Point
  * Creates FastAPI app with CORS enabled
  * Registers routers: csv_router, steps_router
  * All endpoints are currently commented out (placeholder state)

2. routers/ - API Endpoint Definitions
    
    csv_routers.py - CSV Operations:
    Endpoints:
      /csv/upload   ? POST - Upload file ? save to {client_id}/ 
      /csv/list     ? POST - List all files for client
      /csv/preview  ? POST - Read & return JSON preview  
      /csv/process  ? POST - Execute transformation steps
      /csv/kagglecsv? POST - Download Kaggle dataset
    
    steps_router.py - Configuration Management:
      /steps/list     ? List saved configs
      /steps/preview  ? Load config by name

3. models/ - Pydantic Validation Schemas
    
    Client           ? client_id (upload identification)
    Fetch_file       ? client_id + file_name 
    Step             ? step_id, columns, operation dict  
    Process_file     ? Full request for /csv/process endpoint
    kaggle_file_extract ? client_id + data_set_str

4. utils/ - Helper Functions
    
    csvutils.py:
      * csv_filesave()   ? Save uploaded CSV to {client_uid}/
      * csv_json()       ? Convert CSV to JSON (preview)
      * csv()            ? Load CSV into DataFrame
      * csv_filelist()   ? List all CSVs for client
      * conf_save()      ? Persist steps as .conf file
      * extract_kaggle_csv() ? Download & process Kaggle dataset
    
    steputils.py:
      * steps_list()  ? List .conf files
      * conf_json()   ? Load config JSON

    zip.py:
      * unzip() ? Unzip Kaggle archives, cleanup automatically

5. processors/ - Business Logic Implementation    
  
    csvprocessors.py - Core Transformation Engine (MAIN WORKHORSE):
      The process_info() function executes the pipeline:
        1. Loads DataFrame via csv()
        2. Sorts steps by step_id  
        3. Executes each operation sequentially
        4. Returns (success: bool, result: list[dict])
      
    Supported Operations:
      | operation          | cols needed     | effect |
      |-------------------|-----------------|--------|
      | filter            | 1+              | Keep non-null rows  |
      | aggregation        | 1 numeric       | SUM column |
      | drop_columns       | 1+              | Remove columns |
      | rename_columns     | 1+              | col ? {col}_renamed|
      | group_by           | 1+ keys         | GROUP BY + sum measures |
      | duplicate          | 1+              | Create copy cols |
      | add_columns        | 2+              | Sum into new col |
      | multiply_columns   | 2+              | Product into new col|
      | divide             | Exactly 2       | Col1/Col2 |
      | subtract           | Exactly 2       | Col1-Col2 |

    Special handling:
      * Excludes Store, Holiday_Flag from aggregation
      * Returns DataFrame as dict of records at end

6. kagglecsvs.py [DEPRECATED]: Old Kaggle logic, replaced by csvutils

== == ENDPOINT WORKFLOWS == ==

A) Upload Flow:
  POST /csv/upload
    Body: file (UploadFile), clientid (int)
    ? Save CSV to ./client_id/filename.csv
    ? Return: {filename, content_type}

B) List Flow:
  POST /csv/list  
    Body: {client_id}
    ? Scan folder for CSVs
    ? Return: {"files": ["file1.csv", "file2.csv"]}

C) Preview Flow:
  POST /csv/preview
    Body: {client_id, file_name}  
    ? Read CSV ? Convert to JSON
    ? Return: JSON string (DataFrame records)

D) Process Flow:
  POST /csv/process
    Body: {client_id, file_name, steps[]}
    
    Process flow:
      df = csv(client_id, file_name)
      sorted_steps = sort(steps, by step_id)
      
      for step in sorted_steps:
        Extract: operation_type, columns
        Execute corresponding operation
        
      conf_save() ? Persist config
      
    Return: {status: "success", data: [records]}
    On error: HTTPException(500)

E) Kaggle Dataset Flow:
  POST /csv/kagglecsv
    Body: {client_id, data_set_str} (e.g., "rouzbeh/stores-dataset")
    
    Process flow:
      api.dataset_download_files() ? temp directory (unzipped)
      
      Scan for .csv files:
        For each CSV:
          Read ? SpooledTemporaryFile
          csv_filesave() ? Save to client folder
      
    Return: {status, dataset_name, file_data}

F) Config Flow:
  POST /steps/list     ? List configs for client
  POST /steps/preview  ? Load specific config by name

== == KEY DESIGN DECISIONS == ==

1. Client-based Isolation: Each client_id gets own folder (multi-tenant)
2. Config Persistence: Steps saved as .conf files (reusable pipelines)  
3. Sequential Operations: Steps executed in step_id order (pipeline pattern)
4. DataFrame Processing: Pandas for type safety + performance
5. Temp Directories: Kaggle downloads auto-cleanup

== == TODO / INCOMPLETE FEATURES == ==

  * Filter: Needs condition specifiers (threshold, string match)
  * Rename: Needs new column names in step definition
  * Join: Currently placeholder (needs 2nd file + key cols)
  * Group_by: Auto-excludes known identifier columns

== == END OF LOGICAL FLOW DOCUMENTATION == ==
