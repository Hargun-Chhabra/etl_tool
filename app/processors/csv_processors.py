from app.utils.csvutils import csv,conf_save
import pandas as pd
from app.utils.csvutils import csv
import pandas as pd
import numpy as np

async def process_info(client_id, file_name, steps):
    # print(f"DEBUG: Full steps list: {steps}") # Check what actually arrives
    df = await csv(client_id, file_name)

    sorted_steps = sorted(steps, key=lambda step: step['step_id'])

    for i in sorted_steps:
        operand_type = i["operation"]["id"]
        columns = i["columns"]

        if operand_type == "filter":
            if len(columns) < 1:
                return False, None
            col = columns[0]
            df = df[df[col].notna()]

        elif operand_type == "aggregation":
            if len(columns) < 1:
                return False, None
            col = columns[0]
            df[col] = pd.to_numeric(df[col], errors='coerce')
            if not pd.api.types.is_numeric_dtype(df[col]):
                return False, None
            agg_result = df[col].sum()

        elif operand_type == "drop_columns":
            if len(columns) < 1:
                return False, None
            df = df.drop(columns=columns)

        elif operand_type == "rename_columns":
            if len(columns) < 1:
                return False, None
            rename_map = {col: f"{col}_renamed" for col in columns}
            df = df.rename(columns=rename_map)

        elif operand_type == "group_by":
            if len(columns) < 1:
                return False, None
            non_measure_cols = ["Unnamed: 0", "Store", "Holiday_Flag"]
            numeric_cols = df.select_dtypes(include="number").columns
            sum_cols = [
                c for c in numeric_cols
                if c not in columns and c not in non_measure_cols
            ]
            df = df.groupby(columns, as_index=False)[sum_cols].sum()

        elif operand_type == "join":
            if len(columns) < 1:
                return False, None
            pass

        elif operand_type == "duplicate":
            if len(columns) < 1:
                return False, None
            for col in columns:
                df[f"{col}_copy"] = df[col]

        elif operand_type == "add_columns":
            if len(columns) < 2:
                return False, None
            for col in columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            value_holder = df[columns[0]].copy()
            for j in columns[1:]:
                value_holder += df[j]
            df["_".join(columns) + "_sum"] = value_holder

        # FIXED: Changed "multiply_columns" to "multiply" to match the ID in your OPERATONS list
        elif operand_type == "multiply": 
            if len(columns) < 2:
                return False, None
            for col in columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            value_holder = df[columns[0]].copy()
            for j in columns[1:]:
                value_holder *= df[j]
            df["_".join(columns) + "_product"] = value_holder

        elif operand_type == "divide":
            if len(columns) != 2:
                return False, None
            for col in columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            value_holder = df[columns[0]] / df[columns[1]]
            df["_".join(columns) + "_divided"] = value_holder

        elif operand_type == "subtract":
            if len(columns) != 2:
                return False, None
            for col in columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            value_holder = df[columns[0]] - df[columns[1]]
            df["_".join(columns) + "_subtracted"] = value_holder

    # Clean up the data before returning to ensure it's JSON-compliant
    df = df.replace([np.inf, -np.inf], 0.0)
    df = df.fillna(0)

    result = df.to_dict(orient="records")
    await conf_save(file_name, client_id, steps)

    return True, result

