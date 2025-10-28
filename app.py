import streamlit as st
from src import data_loader, data_processing, visualizations, ui, database
from dotenv import load_dotenv
import os

load_dotenv()

def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def main():
    st.set_page_config(page_title="SPARC - Pipeline Analysis", layout="wide")
    load_css("src/styles/styles.css")

    st.markdown('<h1 class="title">🚀 SPARC - Professional Pipeline Analysis</h1>', unsafe_allow_html=True)

    # Database connection
    db_connection = database.get_db_connection()

    if db_connection:
        st.success("Database connected successfully!")
        # Load data
        uploaded_file = ui.sidebar()
        if uploaded_file:
            data, missing_cols = data_loader.load_data(uploaded_file)
            if missing_cols:
                st.error(f"⚠️ The file does not have all the required columns. Please check the names in the Excel file.")
                st.write("❌ Missing columns:", list(missing_cols))
                st.stop()

            # Process data
            processed_data = data_processing.process_data(data)

            # Display metrics and visualizations
            ui.display_metrics(processed_data)
            visualizations.display_visualizations(processed_data)

if __name__ == "__main__":
    main()