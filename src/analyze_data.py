from sqlalchemy import text
from load_to_postgres import get_engine

def get_summary(engine):
    with engine.connect() as conn:
        total = conn.execute(text("SELECT COUNT(*) FROM validation_results")).scalar()
        fails = conn.execute(text("SELECT COUNT(*) FROM validation_results WHERE status='FAIL'")).scalar()
    return {"total_tests": total, "passed": total - fails, "failed": fails,
            "failure_rate_pct": round(fails/total*100, 2)}

def get_failed_tests(engine, limit=10):
    query = text("SELECT test_id, test_time, sensor_0, sensor_1, sensor_2 "
                  "FROM validation_results WHERE status='FAIL' "
                  "ORDER BY test_time LIMIT :limit")
    with engine.connect() as conn:
        return conn.execute(query, {"limit": limit}).mappings().all()

def get_sensor_pass_fail_averages(engine, sensor_cols):
    selects = ", ".join(f"AVG({c}) AS avg_{c}" for c in sensor_cols)
    query = text(f"SELECT status, {selects} FROM validation_results GROUP BY status")
    with engine.connect() as conn:
        return conn.execute(query).mappings().all()

if __name__ == "__main__":
    engine = get_engine()
    print(get_summary(engine))
    print()
    for row in get_failed_tests(engine, limit=5):
        print(dict(row))
    print()
    for row in get_sensor_pass_fail_averages(engine, [f"sensor_{i}" for i in range(15)]):
        print(dict(row))