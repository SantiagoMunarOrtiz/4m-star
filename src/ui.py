import streamlit as st
import pandas as pd

def sidebar():
    st.sidebar.title("📂 Upload Excel File")
    file = st.sidebar.file_uploader("Upload an Excel file", type=["xlsx"])
    return file

def display_metrics(data):
    st.markdown("<h2>📊 Executions Summary</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        total_executions = data.shape[0]
        st.markdown(f'<div class="metric"><div class="metric-label">🔹 Total Executions</div><div class="metric-value">{total_executions}</div></div>', unsafe_allow_html=True)
    with col2:
        total_per_year = data.groupby("YEAR").size().reset_index(name="TOTAL_EXECUTIONS")
        st.markdown(f'<div class="metric"><div class="metric-label">📆 Total Executions per Year</div><div class="metric-value">{total_per_year["TOTAL_EXECUTIONS"].sum()}</div></div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["Pipelines", "Areas", "Performance", "Errors"])

    with tab1:
        st.markdown("<h3>📌 Pipelines with the Highest Number of Retries and Duration</h3>", unsafe_allow_html=True)
        pipeline_retries = data.groupby(["DEFINITION_NAME", "AREA"]).agg(
            RETRY_COUNT=("BUILDNUMBER", "count"),
            TOTAL_DURATION=("DURATION_SECONDS", "sum")
        ).reset_index()
        pipeline_retries["FORMATTED_DURATION"] = pd.to_timedelta(pipeline_retries["TOTAL_DURATION"], unit="s").apply(
            lambda x: f"{x.days}d {x.seconds//3600}h {(x.seconds//60)%60}m {x.seconds%60}s"
        )
        pipeline_retries = pipeline_retries.sort_values(by="TOTAL_DURATION", ascending=False)
        st.dataframe(pipeline_retries)

        st.markdown("<h3>🐉 Top Slowest Pipelines</h3>", unsafe_allow_html=True)
        num_pipelines = st.sidebar.slider("Select the number of slowest pipelines:", min_value=10, max_value=100, step=5, value=10, key="slow_pipelines")
        slow_pipelines = data.nlargest(num_pipelines, "DURATION_SECONDS")
        slow_pipelines["FORMATTED_DURATION"] = slow_pipelines["DURATION_HOURS"].astype(str) + "h " + slow_pipelines["EXACT_DURATION_MINUTES"].astype(str) + "m"
        st.dataframe(slow_pipelines[["BUILDNUMBER", "STARTTIME", "FINISHTIME", "FORMATTED_DURATION", "AGENT", "REQUESTEDFOR"]])

    with tab2:
        st.markdown("<h3>⏳ Areas with Longest Execution Time</h3>", unsafe_allow_html=True)
        areas_time = data.groupby("AREA")["DURATION_SECONDS"].sum().reset_index().sort_values(by="DURATION_SECONDS", ascending=False)
        areas_time["DURATION_DAYS"] = (areas_time["DURATION_SECONDS"] // 86400).astype(int)
        areas_time["DURATION_HOURS"] = ((areas_time["DURATION_SECONDS"] % 86400) // 3600).astype(int)
        areas_time["DURATION_MINUTES"] = ((areas_time["DURATION_SECONDS"] % 3600) // 60).astype(int)
        areas_time["FORMATTED_DURATION"] = areas_time.apply(
            lambda x: f"{x['DURATION_DAYS']}d {x['DURATION_HOURS']}h {x['DURATION_MINUTES']}m", axis=1
        )
        st.dataframe(areas_time[["AREA", "FORMATTED_DURATION"]])

        st.markdown("<h3>📊 Average Duration by Area and Subarea</h3>", unsafe_allow_html=True)
        avg_duration_by_area = data.groupby(['AREA', 'SUBAREA'])['DURATION'].mean().reset_index()
        avg_duration_by_area['FORMATTED_DURATION'] = (avg_duration_by_area['DURATION'] // 3600).astype(int).astype(str) + "h " + ((avg_duration_by_area['DURATION'] % 3600) // 60).astype(int).astype(str) + "m"
        st.dataframe(avg_duration_by_area[['AREA', 'SUBAREA', 'FORMATTED_DURATION']])

    with tab3:
        st.markdown("<h3>📊 People with the Longest Duration in Each Area per Year</h3>", unsafe_allow_html=True)
        total_duration_by_person = data.groupby(['YEAR', 'AREA', 'REQUESTEDFOR'])['DURATION'].sum().reset_index()
        total_duration_by_person['HOURS'] = (total_duration_by_person['DURATION'] // 3600).astype(int)
        total_duration_by_person['MINUTES'] = ((total_duration_by_person['DURATION'] % 3600) // 60).astype(int)
        total_duration_by_person['FORMATTED_DURATION'] = total_duration_by_person['HOURS'].astype(str) + "h " + total_duration_by_person['MINUTES'].astype(str) + "m"
        
        available_years = sorted(total_duration_by_person['YEAR'].dropna().unique(), reverse=True)
        selected_year = st.sidebar.selectbox("Select a year for duration", available_years, key="duration_year")
        available_areas = sorted(total_duration_by_person['AREA'].dropna().unique())
        selected_area = st.sidebar.selectbox("Select an area for duration", available_areas, key="duration_area")
        
        total_duration_filtered = total_duration_by_person[(total_duration_by_person['YEAR'] == selected_year) & (total_duration_by_person['AREA'] == selected_area)]
        st.dataframe(total_duration_filtered[['YEAR', 'AREA', 'REQUESTEDFOR', 'FORMATTED_DURATION']])

        st.markdown("<h3>📊 Execution Ranking by Person</h3>", unsafe_allow_html=True)
        ranking_people = data.groupby('REQUESTEDFOR')['DURATION'].sum().reset_index().sort_values(by='DURATION', ascending=False)
        ranking_people['FORMATTED_DURATION'] = (ranking_people['DURATION'] // 3600).astype(int).astype(str) + "h " + ((ranking_people['DURATION'] % 3600) // 60).astype(int).astype(str) + "m"
        st.dataframe(ranking_people[['REQUESTEDFOR', 'FORMATTED_DURATION']])

    with tab4:
        st.markdown("<h3>❌ Areas with Most Errors</h3>", unsafe_allow_html=True)
        errors = data[data["RESULT"].isin(["failed", "partiallysucceeded"])]
        areas_errors = errors.groupby("AREA")["BUILDNUMBER"].count().reset_index().rename(columns={"BUILDNUMBER": "ERROR_COUNT"}).sort_values(by="ERROR_COUNT", ascending=False)
        st.dataframe(areas_errors)

        st.markdown("<h3>📀 Error Analysis by Period</h3>", unsafe_allow_html=True)
        period = st.sidebar.radio("Select Period:", ["Day", "Week", "Year"], key="errors_period")
        if period == "Day":
            errors_per_period = errors.groupby(errors["STARTTIME"].dt.date)["BUILDNUMBER"].count().reset_index()
            x_axis, title = "STARTTIME", "Errors per Day"
        elif period == "Week":
            errors_per_period = errors.groupby(errors["STARTTIME"].dt.strftime('%Y-%U'))["BUILDNUMBER"].count().reset_index()
            x_axis, title = "STARTTIME", "Errors per Week"
        else:
            errors_per_period = errors.groupby("YEAR")["BUILDNUMBER"].count().reset_index()
            x_axis, title = "YEAR", "Errors per Year"
        errors_per_period.columns = [x_axis, "ERROR_COUNT"]
        st.dataframe(errors_per_period)