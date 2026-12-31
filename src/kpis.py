import duckdb

data = "'data/frankfurt_clean.parquet'"

kpis = """
    COUNT(*) AS stops,
    ROUND(100.0 * COUNT(*) FILTER (WHERE NOT is_canceled AND delay_in_min < 6)
          / COUNT(*) FILTER (WHERE NOT is_canceled), 1) AS punctual_pct,
    ROUND(AVG(delay_in_min) FILTER (WHERE NOT is_canceled), 1) AS avg_delay,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_canceled) / COUNT(*), 1) AS cancel_pct
"""

print("1. Overall")
duckdb.sql(f"SELECT {kpis} FROM {data}").show()

print("2. By train group")
duckdb.sql(f"SELECT train_group, {kpis} FROM {data} GROUP BY 1 ORDER BY punctual_pct DESC").show()

print("3. By weekday")
duckdb.sql(f"""SELECT dayname(time) AS weekday, {kpis} FROM {data}
GROUP BY 1, isodow(time) ORDER BY isodow(time)""").show()

print("4. By hour")
duckdb.sql(f"SELECT hour(time) AS hour_of_day, {kpis} FROM {data} GROUP BY 1 ORDER BY 1").show(max_rows=30)

print("5. Worst 10 lines (at least 500 stops)")
duckdb.sql(f"""SELECT train_type, line_number, {kpis} FROM {data}
WHERE line_number IS NOT NULL
GROUP BY 1, 2 HAVING COUNT(*) >= 500
ORDER BY punctual_pct ASC LIMIT 10""").show()
