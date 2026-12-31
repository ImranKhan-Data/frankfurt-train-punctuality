import duckdb

data = "'data/frankfurt_hbf.parquet'"

print("A. Are the 495 rows the same?")
print(duckdb.sql(f"""
SELECT COUNT(*) AS both_missing
FROM {data}
WHERE delay_in_min IS NULL AND train_type IS NULL
"""))

print("B. Very early trains")
print(duckdb.sql(f"""
SELECT COUNT(*) FILTER (WHERE delay_in_min < -5) AS more_than_5_early,
       COUNT(*) FILTER (WHERE delay_in_min < -30) AS more_than_30_early
FROM {data}
"""))

print("C. The 5 strangest rows")
print(duckdb.sql(f"""
SELECT train_type, train_number, time, delay_in_min
FROM {data}
ORDER BY delay_in_min ASC NULLS LAST
LIMIT 5
"""))
