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

# asyncio.run(test())