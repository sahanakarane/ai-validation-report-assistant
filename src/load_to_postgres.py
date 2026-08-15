import os
import pandas as pd
from sqlalchemy import create_engine, text

CLEAN_PATH = "data/secom_clean.csv"
SCHEMA_PATH = "database/schema.sql"

def get_engine():
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        raise RuntimeError("Set DATABASE_URL first.")
    return create_engine(db_url)

def apply_schema(engine):
    with open(SCHEMA_PATH) as f:
        schema_sql = f.read()
    with engine.begin() as conn:
        for statement in schema_sql.split(";"):
            statement = statement.strip()
            if statement:
                conn.execute(text(statement))

def load_data(engine):
    df = pd.read_csv(CLEAN_PATH).rename(columns={"Time": "test_time"})
    df.to_sql("validation_results", engine, if_exists="append", index=False)
    return len(df)

if __name__ == "__main__":
    engine = get_engine()
    apply_schema(engine)
    n = load_data(engine)
    print(f"Loaded {n} rows")