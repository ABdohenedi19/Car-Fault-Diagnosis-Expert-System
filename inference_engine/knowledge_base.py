"""Loads the diagnostic knowledge (Neo4j first, CSV as fallback) into memory.

Everything is keyed by ID, never by name: the same symptom name can exist
under several components with different IDs.
"""
import csv
import os
import warnings
from collections import defaultdict
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv is optional
    pass

DEFAULT_CSV_DIR = Path(__file__).resolve().parent.parent / "Data" / "car_fault_csv_output"

CYPHER_ALL_LINKS = """
MATCH (a)-[r]->(b)
RETURN a.id AS a, a.name AS an, type(r) AS rel, b.id AS b, b.name AS bn
"""


class KnowledgeBase:
    def __init__(self):
        self.source = "empty"
        self.names = {}                         # id -> name
        self.system_of = {}                     # component id -> system id
        self.component_of_symptom = {}          # symptom id -> component id
        self.symptoms_of = defaultdict(list)    # component id -> [symptom ids]
        self.procedures_of = defaultdict(list)  # component id -> [procedure ids]
        self.results_of = defaultdict(list)     # procedure id -> [result ids]
        self._ids_by_symptom_name = defaultdict(list)

    # ---------- building ----------
    def _add_link(self, rel, a, b, a_name, b_name):
        self.names[a], self.names[b] = a_name, b_name
        if rel == "hasComponent":
            self.system_of[b] = a
        elif rel == "hasSymptom":
            self._append(self.symptoms_of[a], b)
            self.component_of_symptom[b] = a
        elif rel == "hasDiagnosticProcedure":
            self._append(self.procedures_of[a], b)
        elif rel == "producesResult":
            self._append(self.results_of[a], b)

    @staticmethod
    def _append(lst, x):
        if x not in lst:
            lst.append(x)

    def _index(self):
        self._ids_by_symptom_name.clear()
        for sid in self.component_of_symptom:
            self._ids_by_symptom_name[self.name(sid)].append(sid)

    @classmethod
    def from_csv(cls, csv_dir=None):
        kb = cls()
        path = Path(csv_dir or DEFAULT_CSV_DIR) / "Relationships.csv"
        with open(path, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                r = {k.strip(): (v or "").strip() for k, v in r.items()}
                kb._add_link(r["Relationship"], r["From_ID"], r["To_ID"],
                             r["From_Entity"], r["To_Entity"])
        kb.source = "csv"
        kb._index()
        return kb

    @classmethod
    def from_neo4j(cls, uri, user, password, database=None):
        from neo4j import GraphDatabase
        kb = cls()
        with GraphDatabase.driver(uri, auth=(user, password)) as driver:
            driver.verify_connectivity()
            with driver.session(database=database) as session:
                for row in session.run(CYPHER_ALL_LINKS):
                    kb._add_link(row["rel"], row["a"], row["b"], row["an"], row["bn"])
        kb.source = "neo4j"
        kb._index()
        return kb

    @classmethod
    def load(cls):
        """Neo4j if USE_NEO4J=1 (falls back to CSV on any failure), else CSV."""
        if os.getenv("USE_NEO4J") == "1":
            try:
                return cls.from_neo4j(
                    os.getenv("NEO4J_URI"),
                    os.getenv("NEO4J_USER"),
                    os.getenv("NEO4J_PASSWORD"),
                    os.getenv("NEO4J_DATABASE"),
                )
            except Exception as e:  # connection/auth/paused instance...
                warnings.warn(f"Neo4j unavailable ({type(e).__name__}); using CSV instead.")
        return cls.from_csv()

    # ---------- lookups ----------
    def name(self, id_):
        return self.names.get(id_, id_)

    def unique_symptom_names(self):
        return sorted(self._ids_by_symptom_name)

    def ids_for_symptom_name(self, name):
        return list(self._ids_by_symptom_name.get(name, []))