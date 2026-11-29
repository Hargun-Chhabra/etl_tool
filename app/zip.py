import zipfile
import os 


# def unzip(input_path,output_path):
def unzip(input_path):

    file = [f for f in os.listdir(input_path) if f.endswith(".zip")]
    # print(file)

    for i in file:
        with zipfile.ZipFile(os.path.join(input_path,i)) as f:
            f.extractall(input_path)

    os.remove(os.path.join(input_path,i))
    
