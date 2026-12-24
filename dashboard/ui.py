import pandas as pd


def money(value):
    if pd.isna(value):
        return "N/A"
    return f"${value:,.0f}"


def percentage(value):
    if pd.isna(value):
        return "N/A"
    return f"{value:+.1f}%"


def month_label(value):
    return pd.to_datetime(value).strftime("%B %Y")
