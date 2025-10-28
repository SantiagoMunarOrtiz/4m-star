import os
import pyodbc
import streamlit as st

def get_db_connection():
    connection_string = (
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={os.environ.get('DJ_DB_JOB_MANAGER_HOST')};"
        f"DATABASE={os.environ.get('DJ_DB_JOB_MANAGER_NAME')};"
        f"UID={os.environ.get('DJ_DB_JOB_MANAGER_USER')};"
        f"PWD={os.environ.get('DJ_DB_JOB_MANAGER_PASSWORD')}"
    )
    try:
        connection = pyodbc.connect(connection_string)
        return connection
    except pyodbc.Error as ex:
        sqlstate = ex.args
        if sqlstate == '28000':
            st.error("Authentication error. Please check your credentials.")
        else:
            st.error(f"Database connection error: {ex}")
        return None