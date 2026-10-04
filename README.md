# Netflix Viewing Insights

A Streamlit dashboard for the Netflix viewing dataset. It visualizes the four summaries from `Untitled.py` and adds interactive filters, headline metrics, and filtered CSV export.

## Run

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The customer-level dataset is not included in this public repository. Place your own `Netflix.csv` beside `app.py`, or upload a CSV in the sidebar. The CSV must contain the columns used by the dashboard, including customer, viewing, subscription, and revenue fields.