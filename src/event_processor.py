import pandas as pd


def process_events(df):

    # detect bots
    df["is_bot"] = df["user_id"].astype(str).str.isnumeric()

    # sort events inside match
    df = df.sort_values("ts")

    return df
