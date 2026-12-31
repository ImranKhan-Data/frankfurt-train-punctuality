import duckdb

duckdb.sql("""
COPY (
    SELECT *,
        CASE
            WHEN train_type = 'S' THEN 'S-Bahn'
            WHEN train_type IN ('ICE','IC','EC','ECE','TGV','RJ','RJX','NJ','EN','FLX') THEN 'Long distance'
            ELSE 'Regional'
        END AS train_group,
        arrival_is_canceled OR departure_is_canceled AS is_canceled
    FROM 'data/frankfurt_hbf.parquet'
    WHERE delay_in_min IS NOT NULL
      AND train_type IS NOT NULL
      AND train_type <> 'Bus'
      AND delay_in_min >= -30
) TO 'data/frankfurt_clean.parquet' (FORMAT parquet)
""")

print(duckdb.sql("SELECT COUNT(*) AS clean_rows FROM 'data/frankfurt_clean.parquet'"))
