"""Import the Car Fault Diagnosis CSV files into Neo4j.

Usage:
    pip install neo4j
    python import_graph.py --csv-dir ../Data/car_fault_csv_output \
        --uri bolt://localhost:7687 --user neo4j --password <password> [--wipe]

- IDs, names and relationship names are kept exactly as in the CSV/OWL
  (e.g. C001, hasSymptom), so the graph can be linked to the ontology later.
- Safe to run more than once (MERGE), it never duplicates nodes/relationships.
- Entities are keyed by ID, never by name: many symptom names repeat
  across components and must stay separate nodes.
"""
import argparse, csv, sys
from pathlib import Path

NS = "http://example.org/car-fault-diagnosis#"  # same namespace as the OWL file

# file, id column, name column, label
ENTITIES = [
    ("Vehicle_Systems.csv", "System_ID", "System_Name", "VehicleSystem"),
    ("Components.csv", "Component_ID", "Component_Name", "Component"),
    ("Symptoms.csv", "Symptom_ID", "Symptom_Name", "Symptom"),
    ("Diagnostic_Procedures.csv", "Procedure_ID", "Procedure_Name", "DiagnosticProcedure"),
    ("Diagnostic_Results.csv", "Result_ID", "Result_Name", "DiagnosticResult"),
]
# allowed (from label, to label) per relationship, same as the ontology
RELS = {
    "hasComponent": ("VehicleSystem", "Component"),
    "hasSymptom": ("Component", "Symptom"),
    "hasDiagnosticProcedure": ("Component", "DiagnosticProcedure"),
    "producesResult": ("DiagnosticProcedure", "DiagnosticResult"),
}


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def load(csv_dir):
    nodes, label_of = {}, {}
    for fname, idc, namec, label in ENTITIES:
        rows = []
        for r in read(csv_dir / fname):
            if r[idc] in label_of:
                sys.exit(f"Duplicate ID {r[idc]} in {fname}")
            label_of[r[idc]] = label
            rows.append({"id": r[idc], "name": r[namec], "uri": NS + r[idc]})
        nodes[label] = rows
    rels = {}
    seen = set()
    for r in read(csv_dir / "Relationships.csv"):
        rel, a, b = r["Relationship"], r["From_ID"], r["To_ID"]
        if rel not in RELS:
            sys.exit(f"Unknown relationship {rel}")
        if (label_of.get(a), label_of.get(b)) != RELS[rel]:
            sys.exit(f"Invalid {rel}: {a} ({label_of.get(a)}) -> {b} ({label_of.get(b)})")
        if (a, rel, b) in seen:
            continue
        seen.add((a, rel, b))
        rels.setdefault(rel, []).append({"from": a, "to": b})
    return nodes, rels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv-dir", required=True)
    ap.add_argument("--uri", default="bolt://localhost:7687")
    ap.add_argument("--user", default="neo4j")
    ap.add_argument("--password", required=True)
    ap.add_argument("--database", default="neo4j")
    ap.add_argument("--wipe", action="store_true", help="delete the existing graph first")
    ap.add_argument("--dry-run", action="store_true", help="only validate the CSV files")
    a = ap.parse_args()

    nodes, rels = load(Path(a.csv_dir))
    print("CSV valid:", {k: len(v) for k, v in nodes.items()}, {k: len(v) for k, v in rels.items()})
    if a.dry_run:
        return

    from neo4j import GraphDatabase
    with GraphDatabase.driver(a.uri, auth=(a.user, a.password)) as driver, \
            driver.session(database=a.database) as s:
        if a.wipe:
            s.run("MATCH (n) DETACH DELETE n").consume()
        for label in nodes:
            s.run(f"CREATE CONSTRAINT {label.lower()}_id IF NOT EXISTS "
                  f"FOR (n:{label}) REQUIRE n.id IS UNIQUE").consume()
        for label, rows in nodes.items():
            s.run(f"UNWIND $rows AS r MERGE (n:{label} {{id: r.id}}) "
                  "SET n.name = r.name, n.uri = r.uri", rows=rows).consume()
        for rel, rows in rels.items():
            fl, tl = RELS[rel]
            s.run(f"UNWIND $rows AS r MATCH (a:{fl} {{id: r.from}}), (b:{tl} {{id: r.to}}) "
                  f"MERGE (a)-[:{rel}]->(b)", rows=rows).consume()
        print("Imported. Verifying...")
        for label in nodes:
            n = s.run(f"MATCH (n:{label}) RETURN count(n) AS c").single()["c"]
            ok = "OK" if n == len(nodes[label]) else "MISMATCH"
            print(f"  {label:20} {n:5}  {ok}")
        for rel in rels:
            n = s.run(f"MATCH ()-[r:{rel}]->() RETURN count(r) AS c").single()["c"]
            ok = "OK" if n == len(rels[rel]) else "MISMATCH"
            print(f"  {rel:24} {n:5}  {ok}")


if __name__ == "__main__":
    main()
