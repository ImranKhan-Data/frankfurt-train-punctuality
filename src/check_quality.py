import duckdb

data = "'data/frankfurt_hbf.parquet'"

print("1. Size, duplicates, date range")
print(duckdb.sql(f"""
SELECT COUNT(*) AS n_rows, COUNT(DISTINCT id) AS unique_ids,
       MIN(time) AS first_time, MAX(time) AS last_time
FROM {data}
"""))

print("2. Missing values and cancellations")
print(duckdb.sql(f"""
SELECT COUNT(*) - COUNT(delay_in_min) AS missing_delay,
       COUNT(*) FILTER (WHERE arrival_is_canceled OR departure_is_canceled) AS cancelled
FROM {data}
"""))

print("3. Strange delays (in minutes)")
print(duckdb.sql(f"""
SELECT MIN(delay_in_min) AS smallest, MAX(delay_in_min) AS biggest,
       COUNT(*) FILTER (WHERE delay_in_min > 120) AS over_2_hours
FROM {data}
"""))

print("4. Train types")
print(duckdb.sql(f"""
SELECT train_type, COUNT(*) AS n_rows
FROM {data}
GROUP BY train_type ORDER BY n_rows DESC LIMIT 10
"""))

print("5. Trains per hour (time zone check)")
print(duckdb.sql(f"""
SELECT hour(time) AS hour_of_day, COUNT(*) AS n_rows
FROM {data}
GROUP BY hour_of_day ORDER BY hour_of_day
"""))
