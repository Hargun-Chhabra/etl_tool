import pandas as pd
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
    file_fetcher()