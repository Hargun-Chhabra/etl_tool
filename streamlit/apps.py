import streamlit as st
import json
import pandas as pd
import requests
from typing import Any

# Config
st.set_page_config(page_title="Data Processor", layout="wide")

OPERATIONS = [
    {"id": "filter", "name": "Filter Rows", "description": "Filter rows based on column conditions", "category": "Row Operations"},
    # {"id": "aggregation", "name": "Aggregation", "description": "Perform sum, avg, min, max, count operations", "category": "Aggregation"},
    {"id": "drop_columns", "name": "Drop Columns", "description": "Remove selected columns from dataset", "category": "Column Operations"},
    {"id": "rename_columns", "name": "Rename Columns", "description": "Rename one or more columns", "category": "Column Operations"},
    {"id": "group_by", "name": "Group By", "description": "Group rows based on selected columns", "category": "Aggregation"},
    {"id": "join", "name": "Join", "description": "Combine datasets using keys", "category": "Dataset Operations"},
    {"id": "duplicate", "name": "Duplicate Rows", "description": "Duplicate selected rows", "category": "Row Operations"},
    {"id": "add_columns", "name": "Add Columns", "description": "Create new calculated columns", "category": "Column Operations"},
    {"id": "multiply", "name": "Multiply Columns", "description": "Multiply numeric columns", "category": "Math Operations"},
    {"id": "divide", "name": "Divide Columns", "description": "Divide one column by another", "category": "Math Operations"},
    {"id": "subtract", "name": "Subtract Columns", "description": "Subtract one column from another", "category": "Math Operations"},
]

# BASE BACKEND URL
BASE_URL = "http://172.16.0.4:8000"

st.title("Data Management & Processing")

# Session State Initialization 
if "builder_steps" not in st.session_state:
    st.session_state.builder_steps = []
if "current_file" not in st.session_state:
    st.session_state.current_file = None
if "available_columns" not in st.session_state:
    st.session_state.available_columns = []

# Helper Functions
def safe_json_to_table(raw_data: Any) -> pd.DataFrame:
    """Robustly unwraps and converts data into a Pandas DataFrame."""
    
    if raw_data is None:
        return None
    if isinstance(raw_data, list) and len(raw_data) > 0:
        if isinstance(raw_data[0], str):
            try:
                raw_data = json.loads(raw_data[0])
            except:
                pass
    if isinstance(raw_data, str):
        try:
            raw_data = json.loads(raw_data)
        except:
            pass
    if isinstance(raw_data, dict):
        raw_data = [raw_data]
    try:
        return pd.json_normalize(raw_data)
    except Exception:
        try:
            return pd.DataFrame(raw_data)
        except:
            return None

# Sidebar Configuration
st.sidebar.header("Settings")
client_id = st.sidebar.text_input("Client ID", value="123")
menu = st.sidebar.selectbox(
    "Navigation",
    ["Data Source (Kaggle/Upload)", "File Explorer", "Data Processing"]
)

# Logic Handlers

def handle_kaggle():
    st.header("Kaggle Data Extraction")
    dataset_str = st.text_input("Enter Kaggle Dataset Path", placeholder="e.g. prouzbeh/stores-dataset")
    
    if st.button("Fetch from Kaggle"):
        if dataset_str:
            with st.spinner("Requesting data from FastAPI..."):
                payload = {"client_id": client_id, "data_set_str": dataset_str}
                try:
                    response = requests.post(f"{BASE_URL}/csv/kagglecsv", json=payload)
                    if response.status_code == 200:
                        st.success("Successfully fetched from Kaggle!")
                        df = safe_json_to_table(response.json().get("file_data"))
                        if df is not None:
                            st.dataframe(df, use_container_width=True)
                    else:
                        st.error(f"Backend Error: {response.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
        else:
            st.warning("Please enter a valid dataset path.")

def handle_file_explorer():
    st.header("File Explorer")
    mode = st.radio("Action", ["Upload New File", "List Existing Files"])
    
    if mode == "Upload New File":
        uploaded_file = st.file_uploader("Choose a CSV file")
        if uploaded_file is not None:
            if st.button("Save to System"):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                data = {"clientid": client_id}
                try:
                    res = requests.post(f"{BASE_URL}/csv/upload", files=files, data=data)
                    if res.status_code == 200:
                        st.success("File uploaded successfully.")
                    else:
                        st.error(f"Upload failed: {res.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
    else:
        st.subheader("Browse Files")
        with st.spinner("Fetching file list..."):
            try:
                response = requests.post(f"{BASE_URL}/csv/list", json={"client_id": client_id})
                
                if response.status_code == 200:
                    data_raw = response.json()
                
                    
                    # Logic to correctly handle the wrap
                    if isinstance(data_raw, list) and len(data_raw) > 0:
                        files_data = json.loads(data_raw[0]) if isinstance(data_raw[0], str) else data_raw
                        files_data=files_data
                        
                    else:
                        files_data = data_raw

                    if "files" in files_data and files_data["files"]:
                        selected_file = st.selectbox("Select a file", files_data["files"])
                        if st.button("Preview Selected File"):
                            preview_res = requests.post(f"{BASE_URL}/csv/preview", 
                                                          json={"client_id": client_id, "file_name": selected_file})
                            if preview_res.status_code == 200:
                                raw_data = preview_res.json()
                                df = safe_json_to_table(raw_data)
                                if df is not None:
                                    st.dataframe(df, use_container_width=True)
                                else:
                                    st.json(raw_data)
                    else:
                        st.info("No files found.")
                else:
                    st.error(f"Failed to fetch list: {response.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")



def handle_processing():
    st.header(" Data Processing")
    
    # 1. Fetch the list of files
    try:
        response = requests.post(f"{BASE_URL}/csv/list", json={"client_id": client_id})
        if response.status_code == 200:
            raw_data = response.json()
            if isinstance(raw_data, list) and len(raw_data) > 0:
                files_data = json.loads(raw_data[0]) if isinstance(raw_data[0], str) else raw_data
            else:
                files_data = raw_data

            if "files" in files_data and files_data["files"]:
                st.subheader("Step 1: Select File & Preview")
                file_to_process = st.selectbox("Select file to process", files_data["files"])
                st.session_state.current_file = file_to_process

                # Fetch Preview Data
                if st.button(" Load Preview & Fetch Columns"):
                    preview_res = requests.post(f"{BASE_URL}/csv/preview", 
                                                 json={"client_id": client_id, "file_name": file_to_process})
                    if preview_res.status_code == 200:
                        raw_preview = preview_res.json()
                        df_preview = safe_json_to_table(raw_preview)
                        if df_preview is not None and not df_preview.empty:
                            st.session_state.available_columns = df_preview.columns.tolist()
                            st.session_state.preview_df = df_preview
                            st.success(f"Loaded {len(df_preview)} rows and {len(st.session_state.available_columns)} columns.")
                    else:
                        st.error(f"Failed to fetch preview: {preview_res.text}")

                if "preview_df" in st.session_state and st.session_state.preview_df is not None:
                    with st.expander("View Data Preview", expanded=True):
                        st.dataframe(st.session_state.preview_df, use_container_width=True)

                st.divider()
                st.subheader("Step 2: Build Processing Pipeline (DAG)")
                st.info("Add steps to the pipeline. Use 'Dependency' to link steps (e.g., Step 4 depends on Step 3).")

                # Left side for construction, Right side for the Card Preview
                col_builder, col_preview = st.columns([1, 1])

                with col_builder:
                    # 1. Operation Selection
                    op_idx = st.selectbox(
                        "Choose Operation",
                        options=[o for o in OPERATIONS],
                        format_func=lambda x: f"{x['icon']} {x['name']} ({x['category']})"
                    )
                    
                    # 2. Column Selection
                    if st.session_state.available_columns:
                        selected_cols_input = st.multiselect(
                            "Select Columns for this step", 
                            options=st.session_state.available_columns
                        )
                    else:
                        st.warning("Load Preview first to see available columns.")
                        selected_cols_input = []


                    dependency_ids=[]
                    # 3. Dependency Selection (DAG logic)
                    # This allows a step to point back to a previous step's result
                    if len(st.session_state.builder_steps) > 0:
                        # Create a list of names for the selection box
                        existing_steps = st.session_state.builder_steps
                        step_labels = [f"Step {i+1}: {s['operation']['name']}" for i, s in enumerate(existing_steps)]
                        
                        selected_deps = st.multiselect(
                            "Select Parent Steps (Dependencies)",
                            options=range(len(existing_steps)),
                            format_func=lambda x: step_labels[x]
                        )
                        # Map the selected indices to the actual Step IDs
                        dependency_ids = [existing_steps[i]['step_id'] for i in selected_deps]
                    else:
                        dependency_ids = []
                        st.info("No existing steps yet. First step will have no dependencies.")

                    if st.button("Add Step to Pipeline"):
                        if op_idx and selected_cols_input:
                            new_step = {
                                "step_id": len(st.session_state.builder_steps) + 1,
                                "operation": op_idx,
                                "columns": selected_cols_input,
                                "depends_on": dependency_ids # This is the key for your DAG logic
                            }
                            st.session_state.builder_steps.append(new_step)
                            st.rerun()
                        else:
                            st.warning("Please select an operation and at least one column.")

                with col_preview:
                    if not st.session_state.builder_steps:
                        st.write("No steps added yet. Use the panel on the left to build your pipeline.")
                    else:
                        for i, step in enumerate(st.session_state.builder_steps):
                            with st.container(border=True):
                                op = step["operation"]
                                st.markdown(f"### {op['icon']} {op['name']}")
                                
                                # Show logic for dependencies
                                deps = step.get("depends_on", [])
                                if deps:
                                    st.caption(f"Depends on: Step IDs {', '.join(map(str, deps))}")
                                else:
                                    st.caption("No dependencies (Root Step)")
                                
                                st.caption(f"Category: {op['category']} | Columns: {', '.join(step['columns'])}")
                                
                                if st.button("Remove Step", key=f"rm_{i}"):
                                    st.session_state.builder_steps.pop(i)
                                    st.rerun()
                                
                                if i < len(st.session_state.builder_steps) - 1:
                                    st.markdown("---")

                st.divider()
                
                # Final Execution
                if st.button("Run Processing & Get Result", type="primary"):
                    if not st.session_state.builder_steps:
                        st.error("You must add at least one step to the pipeline before running.")
                    else:
                        with st.spinner("Processing..."):

                            print(st.session_state.builder_steps)
                            res = requests.post(f"{BASE_URL}/csv/process", json={
                                "client_id": client_id,
                                "file_name": file_to_process,
                                "steps": st.session_state.builder_steps # Now contains step_id, operation, columns, and depends_on
                            })
                            
                            if res.status_code == 200:
                                result_data = res.json().get("data", [])
                                if isinstance(result_data, str):
                                    result_data = json.loads(result_data)
                                
                                if not result_data:
                                    st.warning("Process finished, but no data was returned.")
                                else:
                                    st.success(f"Successfully processed {len(result_data)} rows.")
                                    st.dataframe(result_data, use_container_width=True)
                            else:
                                st.error(f"Backend Error: {res.text}")
                else:
                    st.info("Select a file, load preview, and build your pipeline above.")
            else:
                st.info("No files found for this client.")
        else:
            st.error(f"Failed to fetch list: {response.text}")
    except Exception as e:
        st.error(f"Connection error: {e}")


# Navigation
if menu == "Data Source (Kaggle/Upload)":
    handle_kaggle()
elif menu == "File Explorer":
    handle_file_explorer()
else:
    handle_processing()


