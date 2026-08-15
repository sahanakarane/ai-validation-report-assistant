# AI Validation Report Assistant

A prototype that automates the path from raw test data to an engineering
validation report: **Pandas → PostgreSQL → SQL analysis → LangChain + LLM**.

## Architecture

​```mermaid
flowchart TD
    A["SECOM dataset<br/>1,567 records, 590 sensors"] --> B["Pandas cleaning<br/>Selects 15 most-correlated sensors"]
    B --> C["PostgreSQL (Neon)<br/>validation_results table"]
    C --> D["SQL analysis<br/>Failure rate, sensor averages"]
    D --> E["LangChain + Gemini<br/>Generates report from query results"]
    E --> F["Validation report<br/>Markdown file"]
​```

## Data

Uses the [UCI SECOM dataset](https://archive.ics.uci.edu/dataset/179/secom) -
1,567 real production records from a semiconductor wafer fabrication line,
590 sensor readings per record, with a Pass/Fail outcome. This is real,
publicly available industrial data, not synthetic sample data.

## Pipeline

1. **`src/load_data.py`** - loads the raw SECOM CSV, drops unusable sensor
   columns (constant or fully null), and selects the 15 sensors most
   correlated with Pass/Fail so the dataset stays interpretable.
2. **`database/schema.sql`** / **`src/load_to_postgres.py`** - defines the
   Postgres table (hosted on Neon) and loads the cleaned data.
3. **`src/analyze_data.py`** - runs SQL queries: overall failure rate,
   sample of failed tests, and average sensor readings split by PASS/FAIL.
4. **`src/generate_report.py`** - feeds the SQL analysis results into an
   LLM (Google Gemini, via `langchain-google-genai`) through LangChain and
   writes a Markdown validation report to `reports/validation_report.md`.

## Setup

```bash
pip install -r requirements.txt

# Free hosted Postgres - no local install needed
export DATABASE_URL="postgresql://user:password@host/dbname?sslmode=require"

# Free tier - get a key at aistudio.google.com/apikey
export GOOGLE_API_KEY="..."

python src/load_data.py
python src/load_to_postgres.py
python src/analyze_data.py
python src/generate_report.py
```

## Real results on this dataset

- 1,567 total tests, 104 failures -> **6.64% failure rate**
- 590 raw sensor columns reduced to 15 via correlation with the Pass/Fail
  label
- Sensor readings differ noticeably between PASS and FAIL runs for several
  top-ranked sensors (e.g. `sensor_0` averages ~8.5 on failures vs ~2.6 on
  passes) - the generated report highlights these

## Design notes

- The LLM step is provider-agnostic by construction: swapping from Claude
  (Anthropic) to Gemini required changing only the import and the
  `ChatGoogleGenerativeAI(...)` instantiation line - the prompt template
  and all SQL/data logic were untouched.
- Sensor selection uses correlation with the label rather than passing all
  590 raw columns to the LLM, keeping the report grounded and interpretable.

