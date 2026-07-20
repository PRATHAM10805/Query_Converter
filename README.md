# 🚀 QueryMind
### AI-Powered Natural Language to SQL Engine

<p align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![SQLite](https://img.shields.io/badge/SQLite-Database-green)
![Groq](https://img.shields.io/badge/Groq-LLM-orange)
![License](https://img.shields.io/badge/License-MIT-blue)

</p>

---

## 📌 Overview

QueryMind is an AI-powered Text-to-SQL engine that enables users to query databases using natural language.

Instead of writing SQL manually, simply ask questions in English such as:

> Which customers generated the highest revenue?

QueryMind converts the request into optimized SQL using Groq LLM, validates the generated query, automatically fixes SQL errors using a self-healing pipeline, executes it on SQLite, and visualizes the results with interactive Plotly charts.

---

# ✨ Features

- 🧠 Natural Language → SQL Conversion
- ⚡ Powered by Groq LLM
- 🔄 Self-Healing SQL Correction
- 📊 Automatic Chart Generation
- 📁 Upload Your Own CSV Files
- 🗃️ SQLite Database Support
- 📈 Interactive Plotly Dashboards
- 🌐 Streamlit Web Interface
- ⚡ Fast Query Execution

---

# 🏗 System Architecture

```

┌────────────────────┐
│ Natural Language   │
└─────────┬──────────┘
│
▼
┌────────────────────┐
│ Groq LLM │
└─────────┬──────────┘
│
▼
┌────────────────────┐
│ SQL Generation │
└─────────┬──────────┘
│
▼
┌────────────────────┐
│ SQL Validation │
└─────────┬──────────┘
│
▼
┌────────────────────┐
│ Self-Healing Loop │
└─────────┬──────────┘
│
▼
┌────────────────────┐
│ SQLite Database │
└─────────┬──────────┘
│
▼
┌────────────────────┐
│ Plotly Charts │
└────────────────────┘

```

---

# 📂 Project Structure

```text
QueryMind
│
├── app.py
│
├── src
│   ├── sql_engine.py
│   ├── db_loader.py
│
├── data
│   └── ecommerce.db
│
├── assets
│   ├── screenshots
│   ├── architecture.png
│   └── workflow.gif
│
├── requirements.txt
│
└── README.md
```

---

# ⚙ Installation

### Clone Repository

```bash
git clone https://github.com/PRATHAM10805/Query_Converter.git
cd Query_Converter
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Create Groq API Key

Visit:

https://console.groq.com/keys

Create an API Key.

Set it inside your environment.

```bash
GROQ_API_KEY=your_api_key
```

### Run Application

```bash
streamlit run app.py
```

---

# 💬 Example Queries

```
Show top 10 customers

Monthly revenue

Highest selling category

Cancelled orders last month

Average delivery time

Products with highest profit

Top sellers
```

---

# 📊 Workflow

Natural Language

↓

Groq AI

↓

SQL Generation

↓

Validation

↓

Self-Healing

↓

SQLite

↓

Plotly Dashboard

---

# 📸 Screenshots

## Home Page

(Add Screenshot)

---

## Generated SQL

(Add Screenshot)

---

## Dashboard

(Add Screenshot)

---

# 🛠 Technology Stack

Python

Groq API

SQLite

Streamlit

Plotly

Pandas

SQLAlchemy

---

# 🚀 Future Improvements

- Multi-database support

- PostgreSQL

- MySQL

- SQL Server

- Chat History

- Voice Queries

- Authentication

- Docker Deployment

- RAG for Enterprise Databases

---

# 📈 Resume Highlights

✔ Built an AI-powered Text-to-SQL Engine using Groq LLM

✔ Implemented self-healing SQL generation pipeline

✔ Developed automatic visualization engine using Plotly

✔ Designed interactive Streamlit application

✔ Enabled dynamic CSV upload and database generation

---

# 👨‍💻 Author

Pratham Mehta

AI Engineer | Machine Learning | Generative AI

GitHub:
https://github.com/PRATHAM10805
