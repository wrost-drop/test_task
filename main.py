import pandas as pd
from pandas import DataFrame
import glob

INPUT = "./report_csv/*"
OUTPUT = "./output/result.csv"

# Parsing files from directory
def load_files(path: str) -> DataFrame | None:
    files = glob.glob(path)
    dfs = []

    for file in files:
        if file.endswith(".csv"):
            dfs.append(pd.read_csv(file))
        elif file.endswith(".xlsx"):
            dfs.append(pd.read_excel(file))
        else: continue

    if not dfs:
        return None
    return pd.concat(dfs, ignore_index=True)

# Preprocess DataFrame for work
def preprocess(df: DataFrame) -> DataFrame:
    # Normalize column name
    df.columns = df.columns.str.lower().str.strip()

    # Convert columns to numeric type
    df["service_time"] = pd.to_numeric(df.get("service_time"), errors="coerce")
    df["processing_time"] = pd.to_numeric(df.get("processing_time"), errors="coerce")

    # Create total_time column
    df["total_time"] = df.get("service_time") + df.get("processing_time")

    return df


def aggregate(df: DataFrame) -> DataFrame:
    # Group data by employee and operation type
    grouped_df = df.groupby(["employee", "operation_type"])
    return grouped_df.agg(
        clients_count=("total_time", "count"),
        min_time=("total_time", "min"),
        max_time=("total_time", "max"),
        avg_time=("total_time", "mean")
    ).reset_index()
    # convert index to columns

def set_category(avg: int | float) -> str:
    if avg <= 120: return "A"
    elif avg <= 300: return "B"
    else: return "C"

def add_category(df: DataFrame) -> DataFrame:
    # Apply categories to rows
    df["category"] = df["avg_time"].apply(set_category)
    return df

# Pipeline
def main():
    df = load_files(INPUT)
    processed_df = preprocess(df)
    aggregated_df = aggregate(processed_df)
    result = add_category(aggregated_df)

    result.to_csv(OUTPUT, index=False)
    print("Done")

if __name__ == "__main__":
    main()