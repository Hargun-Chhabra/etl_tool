import pandas as pd
import io
import os
import json
from kaggle.api.kaggle_api_extended import KaggleApi
import tempfile
# from zip import unzip
import shutil
from tempfile import SpooledTemporaryFile
from fastapi import UploadFile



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
    # for x in os.listdir(f"/home/hargun/pythonstuff/pythonpractice/mini_proj_01/app/{client_uid}"):
    for x in os.listdir(fr"F:\thinkpadbackups\pythonstuff\pythonpractice\mini_proj_01\{client_uid}"):
        if(x.split(".")[1]=="csv"):
            lis.append(x)

    dic["files"]=lis
    json_str=json.dumps(dic)
    return json_str


async def conf_save(file_name, client_uid,steps):

    os.makedirs(os.path.join(".","conf",str(client_uid)), exist_ok=True)


    with open(f"./conf/{client_uid}/{file_name}.conf","w") as f:
        f.write(json.dumps(steps))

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
        return False, {"message": f"Unsuccessful: {e}"}