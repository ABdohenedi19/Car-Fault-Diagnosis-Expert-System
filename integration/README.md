# Inference Engine & API (handover for the frontend)

This part takes the symptoms a user selects and returns the **possible fault areas**,
the **diagnostic procedures** to run, and the **possible findings** of each procedure,
ranked and explained. The frontend only needs the API described below.

> The source dataset has no repair/solution data, so results are *possible* fault areas,
> not confirmed faults and not repair advice. **Always show the `disclaimer` field in the UI.**

## How it fits together

```
Data/*.csv ──(knowledge_graph/import_graph.py)──▶ Neo4j (Aura)
                                                    │  loaded once at startup
                                                    ▼
                          inference_engine/  (forward chaining)
                                                    │
                                                    ▼
                          integration/api.py  (FastAPI)  ◀── Streamlit / any frontend
```

- If Neo4j is unreachable the engine automatically falls back to the CSV files,
  so the API keeps working. `data_source` in the responses tells you which one is used.
- The UI never talks to Neo4j directly.

## Setup

```powershell
pip install fastapi uvicorn neo4j python-dotenv requests
```

Copy `.env.example` to `.env` and fill in the Neo4j password (ask the team, never commit `.env`).
Without a `.env` (or with `USE_NEO4J=0`) the engine just reads the CSV files.

## Run the API

From the **project root**:

```powershell
uvicorn integration.api:app --reload --port 8000
```

Open http://localhost:8000/docs to try every endpoint in the browser.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | API status, data source (`neo4j` or `csv`), number of symptoms |
| GET | `/symptoms` | Symptom names for the selection list (each name appears once) |
| GET | `/symptoms?q=text` | Same list filtered by text |
| POST | `/diagnose` | Run the diagnosis for the selected symptoms |
| GET | `/rules` | The IF-THEN rules used (for an "explain" screen) |

### POST /diagnose

Request:

```json
{ "symptoms": ["Engine overheating", "Temperature gauge in red zone"], "top_n": 5 }
```

Response:

```json
{
  "results": [
    {
      "component_id": "C0xx",
      "component": "Engine Cooling System",
      "system": "Cooling System",
      "score": 1.0,
      "match_level": "high",
      "matched_symptoms": ["Engine overheating", "Temperature gauge in red zone"],
      "other_known_symptoms": [],
      "explanation": "2 of 2 known symptoms of 'Engine Cooling System' were reported: ...",
      "rules_fired": ["R1", "R2", "R3", "R4"],
      "procedures": [
        {
          "id": "D0xx",
          "name": "Test thermostat operation",
          "possible_results": ["Faulty thermostat", "Thermostat functioning properly"]
        }
      ]
    }
  ],
  "reported_symptoms": ["..."],
  "unknown_symptoms": [],
  "disclaimer": "These are possible fault areas ... not a confirmed diagnosis. ...",
  "data_source": "neo4j"
}
```

Field notes:

- `results` is already sorted best match first.
- `score` = reported symptoms of the component / all known symptoms of the component (0 to 1).
- `match_level` is `high` (>= 0.8), `medium` (>= 0.5) or `low`.
- `unknown_symptoms` lists names that were sent but do not exist (a typo, for example).
- Errors: `422` when `symptoms` is empty or none of them are known.

## Using it from Streamlit

```python
import requests

API = "http://localhost:8000"

names = requests.get(f"{API}/symptoms").json()["symptoms"]

report = requests.post(
    f"{API}/diagnose",
    json={"symptoms": ["Engine overheating"], "top_n": 5},
).json()

for r in report["results"]:
    print(r["system"], "->", r["component"], r["score"])
st_text = report["disclaimer"]   # show this in the UI
```

Without the API (same machine), call the engine directly:

```python
from inference_engine import get_symptom_list, diagnose_by_names
```

## Good to know

- **Send symptom names, not IDs.** The same name exists under several components with different
  IDs, and the engine maps one name to all of its IDs. Show each name once in the list.
- 143 distinct symptom names (196 symptom nodes in the graph).
- Rules live in `inference_engine/rules.py` as data (R1 to R4). New rules go there.
- Ranking and explanations are in `inference_engine/reasoning.py`.

## Tests

```powershell
python -m pytest tests -v
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `data_source` is `csv` but you expected `neo4j` | Check `.env` (`USE_NEO4J=1`, URI, user, database, password). The free Aura instance pauses when idle, so resume it at https://console.neo4j.io |
| `ImportError: cannot import name 'DiagnosisEngine'` | Run from the project root; `inference_engine/__init__.py` must exist and `integration/__init__.py` must be empty |
| Port 8000 already in use | `uvicorn integration.api:app --port 8001` |