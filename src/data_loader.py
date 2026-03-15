import os
import pandas as pd
import pyarrow.parquet as pq


def load_parquet_file(filepath):

    table = pq.read_table(filepath)
    df = table.to_pandas()

    # decode event bytes
    df["event"] = df["event"].apply(
        lambda x: x.decode("utf-8") if isinstance(x, bytes) else x
    )

    return df


def load_dataset(base_path="data/player_data"):

    frames = []

    for day in os.listdir(base_path):

        day_path = os.path.join(base_path, day)

        if not os.path.isdir(day_path):
            continue

        for file in os.listdir(day_path):

            filepath = os.path.join(day_path, file)

            try:
                table = pq.read_table(filepath)
                df = table.to_pandas()

                df["event"] = df["event"].apply(
                    lambda x: x.decode("utf-8") if isinstance(x, bytes) else x
                )

                frames.append(df)

            except:
                continue

    return pd.concat(frames, ignore_index=True)
