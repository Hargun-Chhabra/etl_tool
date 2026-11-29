import os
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
    return json_str