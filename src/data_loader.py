import pandas as pd
import re
import streamlit as st

def convert_date(date):
    try:
        clean_date = re.sub(r"\s*a\. m\.", " AM", str(date))
        clean_date = re.sub(r"\s*p\. m\.", " PM", clean_date)
        return pd.to_datetime(clean_date, format="%d/%m/%Y %I:%M:%S %p", errors="coerce")
    except Exception:
        return pd.NaT

def load_data(file):
    df = pd.ExcelFile(file)
    sheets = df.sheet_names
    sheet_name = st.sidebar.selectbox("Select a sheet:", sheets)
    
    data = df.parse(sheet_name)
    data.columns = data.columns.str.strip().str.upper()
    
    required_columns = {"AGENT", "BUILDNUMBER", "STATUS","DIFERENCIA_TIEMPO", "PROYECTO", "REQUESTEDFOR", "STARTTIME", "QUEUETIME", "AREA", "SOURCEBRANCH", "RESULT", "NAME_REPO", "DEFINITION_NAME", "DEFINITION_NAME.1", "FINISHTIME", "SUBAREA"}
    detected_columns = set(data.columns)
    missing_columns = required_columns - detected_columns
    
    if missing_columns:
        return None, missing_columns
    
    for col in ["STARTTIME", "FINISHTIME", "QUEUETIME"]:
        data[col] = data[col].astype(str).apply(convert_date)
    
    null_records = data[data["STARTTIME"].isna()]
    if not null_records.empty:
        st.warning(f"⚠️ There are {len(null_records)} records with a null STARTTIME. These records cannot be analyzed correctly.")
        st.dataframe(null_records)
    
    data = data.dropna(subset=["STARTTIME"])
    return data, None