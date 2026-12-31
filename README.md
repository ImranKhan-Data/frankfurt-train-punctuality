# Train punctuality at Frankfurt (Main) Hbf

When, and on which trains, is Frankfurt's main station late? This project answers that with one year of data (December 2025 to November 2026) and an interactive dashboard.

![Dashboard](docs/screenshots/dashboard.png)

## Key findings
Punctual means less than 6 minutes late, measured per train stop at Frankfurt Hbf. Cancelled stops are counted separately.

- Overall, **75.1%** of stops were punctual, the average delay was 5.1 minutes and 5.1% were cancelled.
- **Long distance** trains were punctual at 53.6% of stops, regional trains at 73.8% and S-Bahn at 82.4%.
- The **evening peak** is weakest: 64.6% punctual between 18:00 and 18:59, compared with 91.9% between 04:00 and 04:59.
- **Weekends** are better: Sunday 83.8%, Tuesday 72.0%.
- **July** was the weakest month (70.0%), **November** the best (79.1%).

## Data
[piebro/deutsche-bahn-data](https://huggingface.co/datasets/piebro/deutsche-bahn-data) (CC BY 4.0), based on Deutsche Bahn APIs. Frankfurt Hbf has two station numbers, and both are used: `08000105` (main station) and `08098105` (underground S-Bahn).

## Cleaning rules
697,412 rows remain after these steps:
- remove rows without a delay or train type
- remove rows more than 30 minutes early (assumed to be errors)
- remove replacement buses
- keep cancelled stops, but leave them out of punctuality and average delay

## Limitations
- One station and one year only.
- The number of S-Bahn rows drops in July 2026. The reason has not been verified.

## Run it
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
mkdir -p data/raw
for m in 2025-12 2026-01 2026-02 2026-03 2026-04 2026-05 2026-06 2026-07 2026-08 2026-09 2026-10 2026-11; do
  curl -L --fail -o data/raw/data-$m.parquet https://huggingface.co/datasets/piebro/deutsche-bahn-data/resolve/main/monthly_processed_data/data-$m.parquet
done
python src/filter_frankfurt.py
python src/clean_data.py
streamlit run app.py
```
The download is about 4 GB.

## Tools
Python, DuckDB (SQL), Streamlit, Plotly.

Built with AI assistance (Claude): I ran the data steps, and the dashboard code was written by the AI assistant.

This is an independent student project, not affiliated with Deutsche Bahn.
