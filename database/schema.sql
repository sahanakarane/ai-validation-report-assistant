DROP TABLE IF EXISTS validation_results;

CREATE TABLE validation_results (
    test_id     INT PRIMARY KEY,
    test_time   TIMESTAMP,
    status      VARCHAR(10),
    sensor_0    FLOAT, sensor_1  FLOAT, sensor_2  FLOAT, sensor_3  FLOAT,
    sensor_4    FLOAT, sensor_5  FLOAT, sensor_6  FLOAT, sensor_7  FLOAT,
    sensor_8    FLOAT, sensor_9  FLOAT, sensor_10 FLOAT, sensor_11 FLOAT,
    sensor_12   FLOAT, sensor_13 FLOAT, sensor_14 FLOAT
);

CREATE INDEX idx_validation_status ON validation_results (status);