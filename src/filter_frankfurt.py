import duckdb

duckdb.sql("""
COPY (
    SELECT *
    FROM read_parquet('data/raw/*.parquet', union_by_name=true)
    WHERE eva IN ('08000105', '08098105')
) TO 'data/frankfurt_hbf.parquet' (FORMAT parquet)
""")

print(duckdb.sql("""
SELECT strftime(time, '%Y-%m') AS month, eva, COUNT(*) AS n_rows
FROM 'data/frankfurt_hbf.parquet'
GROUP BY ALL
ORDER BY month, eva
"""))
