from pathlib import Path
import csv
import re
import sys

try:
    from rdflib import Graph, Namespace, URIRef, Literal, RDF, RDFS, OWL, XSD
except ImportError:
    print("Install the required package first: py -m pip install rdflib")
    sys.exit(1)

# Put this script in the same folder as the six CSV files.
FOLDER = Path(__file__).resolve().parent
OUTPUT = FOLDER / "CarFaultDiagnosis.owl"
NS = Namespace("http://example.org/car-fault-diagnosis#")

ENTITY_FILES = [
    ("Vehicle_Systems.csv", "System_ID", "System_Name", "VehicleSystem"),
    ("Components.csv", "Component_ID", "Component_Name", "Component"),
    ("Symptoms.csv", "Symptom_ID", "Symptom_Name", "Symptom"),
    ("Diagnostic_Procedures.csv", "Procedure_ID", "Procedure_Name", "DiagnosticProcedure"),
    ("Diagnostic_Results.csv", "Result_ID", "Result_Name", "DiagnosticResult"),
]

CLASSES = [item[3] for item in ENTITY_FILES]

# Add aliases here if the Relationship column uses other wording.
PROPERTY_ALIASES = {
    "hascomponent": "hasComponent",
    "component": "hasComponent",
    "belongsto": "hasComponent",
    "hassymptom": "hasSymptom",
    "indicates": "hasSymptom",
    "hasdiagnosticprocedure": "hasDiagnosticProcedure",
    "diagnosedby": "hasDiagnosticProcedure",
    "testedby": "hasDiagnosticProcedure",
    "producesresult": "producesResult",
    "hasresult": "producesResult",
    "resultof": "producesResult",
}
PROPERTY_TYPES = {
    "hasComponent": ("VehicleSystem", "Component"),
    "hasSymptom": ("Component", "Symptom"),
    "hasDiagnosticProcedure": ("Component", "DiagnosticProcedure"),
    "producesResult": ("DiagnosticProcedure", "DiagnosticResult"),
}


def norm(value):
    return re.sub(r"[^a-z0-9]", "", (value or "").strip().lower())


def local_name(value):
    value = re.sub(r"\s+", "_", (value or "").strip())
    value = re.sub(r"[^A-Za-z0-9_.-]", "_", value)
    if not value:
        return "Unnamed"
    if not re.match(r"[A-Za-z_]", value):
        value = "item_" + value
    return value


def read_csv(filename):
    path = FOLDER / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {filename}")
    content = path.read_text(encoding="utf-8-sig")
    try:
        dialect = csv.Sniffer().sniff(content[:8192], delimiters=",;|\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(content.splitlines(), dialect=dialect)
    if not reader.fieldnames:
        raise ValueError(f"{filename} has no header row.")
    reader.fieldnames = [h.strip() for h in reader.fieldnames]
    rows = []
    for row in reader:
        rows.append({(k or "").strip(): (v or "").strip() for k, v in row.items()})
    return reader.fieldnames, rows


def require_headers(filename, headers, expected):
    missing = [h for h in expected if h not in headers]
    if missing:
        raise ValueError(
            f"{filename}: missing headers {missing}. Actual headers: {headers}"
        )


def main():
    g = Graph()
    g.bind("", NS)
    g.bind("owl", OWL)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)

    ontology = URIRef(NS)
    g.add((ontology, RDF.type, OWL.Ontology))
    g.add((ontology, RDFS.label, Literal("Car Fault Diagnosis Ontology", lang="en")))

    # Create the five main classes.
    for name in CLASSES:
        g.add((NS[name], RDF.type, OWL.Class))
        g.add((NS[name], RDFS.label, Literal(name, lang="en")))

    # Load entities and create individuals. CSV IDs are used as stable individual IRIs.
    by_id, by_label, loaded_rows = {}, {}, {}
    for filename, id_col, label_col, class_name in ENTITY_FILES:
        headers, rows = read_csv(filename)
        require_headers(filename, headers, [id_col, label_col])
        loaded_rows[filename] = rows

        for row in rows:
            entity_id, label = row.get(id_col, ""), row.get(label_col, "")
            if not entity_id or not label:
                print(f"Warning: empty ID/name row skipped in {filename}: {row}")
                continue
            if entity_id in by_id:
                print(f"Warning: duplicate ID '{entity_id}' skipped in {filename}.")
                continue

            uri = NS[local_name(entity_id)]
            g.add((uri, RDF.type, NS[class_name]))
            g.add((uri, RDFS.label, Literal(label, lang="en")))
            item = {"id": entity_id, "label": label, "class": class_name, "uri": uri}
            by_id[entity_id] = item
            by_label[norm(label)] = item

    # Declare the four main object properties.
    for prop, (domain, range_) in PROPERTY_TYPES.items():
        g.add((NS[prop], RDF.type, OWL.ObjectProperty))
        g.add((NS[prop], RDFS.label, Literal(prop, lang="en")))
        g.add((NS[prop], RDFS.domain, NS[domain]))
        g.add((NS[prop], RDFS.range, NS[range_]))

    # Preserve the Data Property already created in WebProtégé.
    g.add((NS.componentDescription, RDF.type, OWL.DatatypeProperty))
    g.add((NS.componentDescription, RDFS.domain, NS.Component))
    g.add((NS.componentDescription, RDFS.range, XSD.string))
    g.add((NS.componentDescription, RDFS.label, Literal("componentDescription", lang="en")))

    # One set prevents duplicate triples, including the manually created relationship.
    triples = set()

    # Read Relationships.csv and use its From_ID / To_ID references.
    headers, rel_rows = read_csv("Relationships.csv")
    require_headers(
        "Relationships.csv",
        headers,
        ["From_ID", "From_Entity", "Relationship", "To_ID", "To_Entity", "Evidence"],
    )

    for row in rel_rows:
        source = by_id.get(row.get("From_ID", ""))
        target = by_id.get(row.get("To_ID", ""))
        rel_text = row.get("Relationship", "")

        if not source or not target:
            print(
                "Warning: relationship skipped; ID not found:",
                row.get("From_ID"), "->", row.get("To_ID")
            )
            continue

        prop = PROPERTY_ALIASES.get(norm(rel_text))
        if not prop:
            prop = local_name(rel_text)
            print(f"Note: unrecognized relationship '{rel_text}' -> property '{prop}'")
            g.add((NS[prop], RDF.type, OWL.ObjectProperty))
            g.add((NS[prop], RDFS.label, Literal(rel_text, lang="en")))
            g.add((NS[prop], RDFS.domain, NS[source["class"]]))
            g.add((NS[prop], RDFS.range, NS[target["class"]]))

        triples.add((source["uri"], NS[prop], target["uri"]))

    # Add the relationship entered manually in WebProtégé, but only once.
    # If it is already present in Relationships.csv, set-based deduplication handles it.
    manual_source = by_label.get(norm("Cooling System"))
    manual_target = by_label.get(norm("Engine Cooling System"))
    if manual_source and manual_target:
        triples.add((manual_source["uri"], NS.hasComponent, manual_target["uri"]))
    else:
        print(
            "Warning: could not find the labels 'Cooling System' and/or "
            "'Engine Cooling System' in the CSV files. The manual triple was not added."
        )

    # Also derive the same parent-child links from the CSV foreign keys.
    # These are deduplicated against Relationships.csv and the manual triple.
    foreign_keys = [
        ("Components.csv", "Component_ID", "System_ID", "hasComponent"),
        ("Symptoms.csv", "Symptom_ID", "Component_ID", "hasSymptom"),
        ("Diagnostic_Procedures.csv", "Procedure_ID", "Component_ID", "hasDiagnosticProcedure"),
        ("Diagnostic_Results.csv", "Result_ID", "Procedure_ID", "producesResult"),
    ]
    for filename, child_id_col, parent_id_col, prop in foreign_keys:
        for row in loaded_rows[filename]:
            child = by_id.get(row.get(child_id_col, ""))
            parent = by_id.get(row.get(parent_id_col, ""))
            if child and parent:
                triples.add((parent["uri"], NS[prop], child["uri"]))

    for triple in triples:
        g.add(triple)

    g.serialize(destination=str(OUTPUT), format="xml")
    print("\nOWL file generated successfully:")
    print(OUTPUT)
    print(f"Individuals: {len(by_id)}")
    print(f"Unique relationships: {len(triples)}")
    print("The manually created CoolingSystem -> hasComponent -> EngineCoolingSystem")
    print("triple is included at most once.")
    print("\nReview warnings and the generated ontology before using it in WebProtégé.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nERROR: {exc}")
        sys.exit(1)
