import pandas as pd

RAW_PATH = "data/secom.csv"
CLEAN_PATH = "data/secom_clean.csv"
TOP_N_SENSORS = 15

def load_raw(path=RAW_PATH):
    df = pd.read_csv(path)
    df["Time"] = pd.to_datetime(df["Time"])
    return df

def clean_and_select(df, top_n=TOP_N_SENSORS):
    label = df["Pass/Fail"]
    sensors = df.drop(columns=["Time", "Pass/Fail"])

    # drop sensors that are useless: all-null or same value everywhere
    sensors = sensors.dropna(axis=1, how="all")
    sensors = sensors.loc[:, sensors.nunique(dropna=True) > 1]

    # fill missing readings with the column median
    sensors = sensors.fillna(sensors.median())

    # keep only the sensors most correlated with pass/fail
    correlations = sensors.corrwith(label).abs().sort_values(ascending=False)
    top_sensors = correlations.head(top_n).index.tolist()

    clean = df[["Time", "Pass/Fail"]].join(sensors[top_sensors])
    clean = clean.rename(columns={c: f"sensor_{i}" for i, c in enumerate(top_sensors)})
    clean = clean.rename(columns={"Pass/Fail": "status"})
    clean["status"] = clean["status"].map({-1: "PASS", 1: "FAIL"})
    clean["test_id"] = range(1, len(clean) + 1)

    cols = ["test_id", "Time", "status"] + [f"sensor_{i}" for i in range(len(top_sensors))]
    return clean[cols]

if __name__ == "__main__":
    raw = load_raw()
    clean = clean_and_select(raw)
    clean.to_csv(CLEAN_PATH, index=False)

    total = len(clean)
    fails = (clean["status"] == "FAIL").sum()
    print(f"Total: {total} | Fail: {fails} | Failure rate: {fails/total*100:.2f}%")