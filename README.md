# 🧠 QueryMind — Natural Language to SQL Engine

Ask questions in plain English → get SQL, results, and charts instantly.

## Setup — 3 steps

### Step 1 — Install libraries
```
pip install -r requirements.txt
```

### Step 2 — Get free Gemini API key
Go to: https://aistudio.google.com
Click "Get API Key" → Create → Copy it

### Step 3 — Run
```
streamlit run app.py
```
Open: http://localhost:8501

---

## Project structure
```
querymind/
├── app.py              ← Streamlit UI
├── src/
│   ├── sql_engine.py   ← NL→SQL with self-healing
│   └── db_loader.py    ← Sample DB + CSV loader
├── data/
│   └── ecommerce.db    ← Auto-created on first run
└── requirements.txt
```

---

## Sample questions to try
- Show me top 10 customers by total order value
- Which product category has the most sales?
- What is the monthly revenue trend for 2023?
- How many orders were cancelled last month?
- Which sellers have the highest rating?
- Average delivery time by city?

---

## Resume bullets
- Built QueryMind, a Text-to-SQL engine using Gemini 1.5 Flash — converts NL questions to validated SQLite queries with self-healing error correction loop
- Auto-generates Plotly charts (line/bar/pie) based on result type; supports user CSV upload; deployed on Streamlit
