import streamlit as st
import plotly.express as px

def display_visualizations(data):
    st.subheader("📊 Visualizations")

    # Executions per month
    selected_year = st.sidebar.selectbox("Select the year to visualize:", sorted(data["YEAR"].dropna().unique(), reverse=True), index=0)
    filtered_executions = data[data["YEAR"] == selected_year].groupby(["MONTH_NAME", "AGENT"]).size().reset_index(name="EXECUTION_COUNT")
    fig_executions = px.bar(
        filtered_executions, x="MONTH_NAME", y="EXECUTION_COUNT", color="AGENT",
        title=f"Verified Executions per Month in {selected_year}",
        labels={"MONTH_NAME": "Month", "EXECUTION_COUNT": "Number of Executions", "AGENT": "Agent"},
        barmode="group"
    )
    st.plotly_chart(fig_executions)

    # Executions per agent
    fig_agent_year = px.bar(
        data[data["YEAR"] == selected_year].groupby("AGENT").size().reset_index(name="EXECUTION_COUNT"),
        x="AGENT", y="EXECUTION_COUNT",
        title=f"Executions per Agent in {selected_year}",
        labels={"AGENT": "Agent", "EXECUTION_COUNT": "Number of Executions"},
        color="EXECUTION_COUNT",
        color_continuous_scale="viridis"
    )
    fig_agent_year.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_agent_year)

    # Areas with longest execution time
    areas_time = data.groupby("AREA")["DURATION_SECONDS"].sum().reset_index().sort_values(by="DURATION_SECONDS", ascending=False)
    areas_time["TOTAL_DURATION_HOURS"] = (areas_time["DURATION_SECONDS"] / 3600).round(1)
    fig_time = px.bar(
        areas_time,
        x="TOTAL_DURATION_HOURS",
        y="AREA",
        orientation='h',
        title="Areas with Longest Execution Time",
        labels={"TOTAL_DURATION_HOURS": "Execution Time (hours)", "AREA": "Area"},
        color="TOTAL_DURATION_HOURS",
        color_continuous_scale="Blues"
    )
    st.plotly_chart(fig_time)

    # Areas with most errors
    errors = data[data["RESULT"].isin(["failed", "partiallysucceeded"])]
    areas_errors = errors.groupby("AREA")["BUILDNUMBER"].count().reset_index().rename(columns={"BUILDNUMBER": "ERROR_COUNT"}).sort_values(by="ERROR_COUNT", ascending=False)
    fig_errors = px.bar(
        areas_errors,
        x="ERROR_COUNT",
        y="AREA",
        orientation='h',
        title="Areas with Most Errors",
        labels={"ERROR_COUNT": "Number of Errors", "AREA": "Area"},
        color="ERROR_COUNT",
        color_continuous_scale="Reds"
    )
    st.plotly_chart(fig_errors)

    # Slowest pipelines
    num_pipelines = st.sidebar.slider("Select the number of slowest pipelines:", min_value=10, max_value=100, step=5, value=10)
    slow_pipelines = data.nlargest(num_pipelines, "DURATION_SECONDS")
    fig_pipelines = px.bar(slow_pipelines, x="BUILDNUMBER", y="DURATION_MINUTES",
                           title=f"Top {num_pipelines} Slowest Pipelines", labels={"DURATION_MINUTES": "Duration (Minutes)", "BUILDNUMBER": "Build Number"},
                           color="DURATION_MINUTES",
                           color_continuous_scale="Reds")
    st.plotly_chart(fig_pipelines)

    # Errors per period
    period = st.sidebar.radio("Select Period:", ["Day", "Week", "Year"], key="errors")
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
    fig_interactive_errors = px.line(errors_per_period, x=x_axis, y="ERROR_COUNT", markers=True,
                                      title=title, labels={"ERROR_COUNT": "Number of Errors"})
    st.plotly_chart(fig_interactive_errors)

    # Duration per person
    total_duration_by_person = data.groupby(['YEAR', 'AREA', 'REQUESTEDFOR'])['DURATION'].sum().reset_index()
    total_duration_by_person['HOURS'] = (total_duration_by_person['DURATION'] // 3600).astype(int)
    total_duration_by_person['MINUTES'] = ((total_duration_by_person['DURATION'] % 3600) // 60).astype(int)
    total_duration_by_person['FORMATTED_DURATION'] = total_duration_by_person['HOURS'].astype(str) + "h " + total_duration_by_person['MINUTES'].astype(str) + "m"
    
    available_years = sorted(total_duration_by_person['YEAR'].dropna().unique(), reverse=True)
    selected_year_duration = st.sidebar.selectbox("Select a year for duration", available_years)
    available_areas = sorted(total_duration_by_person['AREA'].dropna().unique())
    selected_area_duration = st.sidebar.selectbox("Select an area for duration", available_areas)
    
    total_duration_filtered = total_duration_by_person[(total_duration_by_person['YEAR'] == selected_year_duration) & (total_duration_by_person['AREA'] == selected_area_duration)]
    
    fig_duration = px.bar(total_duration_filtered, x='REQUESTEDFOR', y='DURATION', color='REQUESTEDFOR',
                 title=f'Total Duration per Person in {selected_area_duration} - Year {selected_year_duration}',
                 labels={'DURATION': 'Duration (seconds)', 'REQUESTEDFOR': 'Person'},
                 hover_data=['FORMATTED_DURATION'])
    st.plotly_chart(fig_duration, use_container_width=True)

    # Trends over time
    fig_trends = px.line(data, x='STARTTIME', y='DURATION', title='Execution Time Evolution', labels={'DURATION': 'Duration (hours)'}, hover_data=['FORMATTED_DURATION'])
    st.plotly_chart(fig_trends)

    # Agent workload
    fig_agents = px.bar(data.groupby('AGENT')['DURATION'].sum().reset_index(), x='AGENT', y='DURATION', title='Workload per Agent', labels={'DURATION': 'Duration (hours)'}, hover_data=['DURATION'])
    st.plotly_chart(fig_agents)