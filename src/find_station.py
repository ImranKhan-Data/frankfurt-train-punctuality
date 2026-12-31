import duckdb

query = """
SELECT station_name, xml_station_name, eva, COUNT(*) AS n_rows
FROM 'data/raw/data-2026-11.parquet'
WHERE station_name ILIKE '%Frankfurt%Hbf%'
   OR xml_station_name ILIKE '%Frankfurt%Hbf%'
GROUP BY ALL
ORDER BY n_rows DESC
"""

print(duckdb.sql(query))

