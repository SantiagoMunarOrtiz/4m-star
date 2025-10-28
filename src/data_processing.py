import pandas as pd
from datetime import datetime

def process_data(data):
    # Add year, month, and month name columns
    data["YEAR"] = data["STARTTIME"].dt.year
    data["MONTH"] = data["STARTTIME"].dt.month
    data["MONTH_NAME"] = data["STARTTIME"].dt.strftime("%B")

    # Order months chronologically
    month_order = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]
    data["MONTH_NAME"] = pd.Categorical(data["MONTH_NAME"], categories=month_order, ordered=True)

    # Filter data to the current year and month
    current_year = datetime.now().year
    current_month = datetime.now().month
    filtered_data = data[(data["YEAR"] < current_year) | ((data["YEAR"] == current_year) & (data["MONTH"] <= current_month))]

    # Calculate durations and other metrics
    data["DURATION_SECONDS"] = (data["FINISHTIME"] - data["STARTTIME"]).dt.total_seconds().clip(lower=0).fillna(0)
    data["DURATION_MINUTES"] = (data["DURATION_SECONDS"] / 60).astype(int)
    data["DURATION_HOURS"] = (data["DURATION_SECONDS"] / 3600).astype(int)
    data["EXACT_DURATION_MINUTES"] = ((data["DURATION_SECONDS"] % 3600) / 60).astype(int)
    data["WAITING_TIME_SECONDS"] = (data["STARTTIME"] - data["QUEUETIME"]).dt.total_seconds().clip(lower=0).fillna(0)
    data["WAITING_TIME_MINUTES"] = (data["WAITING_TIME_SECONDS"] / 60).round(1)
    data['DURATION'] = (data['FINISHTIME'] - data['STARTTIME']).dt.total_seconds().fillna(0)
    data['HOURS'] = (data['DURATION'] // 3600).astype(int)
    data['MINUTES'] = ((data['DURATION'] % 3600) // 60).astype(int)
    data['FORMATTED_DURATION'] = data['HOURS'].astype(str) + "h " + data['MINUTES'].astype(str) + "m"

    return data