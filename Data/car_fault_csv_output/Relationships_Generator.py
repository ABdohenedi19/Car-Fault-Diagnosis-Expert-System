#!/usr/bin/env python3
"""
Build Relationships.csv from the five Car Fault Diagnosis CSV files.

Expected input files (in the same folder as this script, or pass --input-dir):
  Vehicle_Systems.csv
  Components.csv
  Symptoms.csv
  Diagnostic_Procedures.csv
  Diagnostic_Results.csv

The script only creates a relationship when the relevant foreign-key column
exists and contains a matching ID. It does not invent missing links.
"""

import argparse
import csv
from pathlib import Path


def normalize(value):
    return str(value or "").strip().lower().replace(" ", "").replace("-", "").replace("_", "")


def read_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError(f"No header row found in {path.name}")
        return reader.fieldnames, list(reader)


def find_column(fieldnames, candidates):
    lookup = {normalize(name): name for name in fieldnames}
    for candidate in candidates:
        found = lookup.get(normalize(candidate))
        if found:
            return found
    return None


def get_value(row, column):
    return str(row.get(column, "") or "").strip() if column else ""


def add_relationship(output, from_id, from_name, relation, to_id, to_name, evidence):
    if not (from_id and from_name and to_id and to_name):
        return
    output.append({
        "From_ID": from_id,
        "From_Entity": from_name,
        "Relationship": relation,
        "To_ID": to_id,
        "To_Entity": to_name,
        "Evidence": evidence,
    })


def main():
    parser = argparse.ArgumentParser(
        description="Create Relationships.csv from the five car-fault CSV files."
    )
    parser.add_argument(
        "--input-dir", default=".",
        help="Folder containing the five input CSV files (default: current folder)."
    )
    parser.add_argument(
        "--output", default="Relationships.csv",
        help="Output CSV filename (default: Relationships.csv)."
    )
    args = parser.parse_args()

    folder = Path(args.input_dir)
    output_path = Path(args.output)
    if not output_path.is_absolute():
        output_path = folder / output_path

    systems_fields, systems = read_csv(folder / "Vehicle_Systems.csv")
    components_fields, components = read_csv(folder / "Components.csv")
    symptoms_fields, symptoms = read_csv(folder / "Symptoms.csv")
    procedures_fields, procedures = read_csv(folder / "Diagnostic_Procedures.csv")
    results_fields, results = read_csv(folder / "Diagnostic_Results.csv")

    # Identify ID/name columns. Several common header spellings are supported.
    sys_id_col = find_column(systems_fields, ["System_ID", "SystemID", "ID"])
    sys_name_col = find_column(systems_fields, ["System_Name", "SystemName", "Name"])

    comp_id_col = find_column(components_fields, ["Component_ID", "ComponentID", "ID"])
    comp_name_col = find_column(components_fields, ["Component_Name", "ComponentName", "Name"])
    comp_sys_fk = find_column(components_fields, ["System_ID", "SystemID"])

    sym_id_col = find_column(symptoms_fields, ["Symptom_ID", "SymptomID", "ID"])
    sym_name_col = find_column(symptoms_fields, ["Symptom_Name", "SymptomName", "Name"])
    sym_comp_fk = find_column(symptoms_fields, ["Component_ID", "ComponentID"])

    proc_id_col = find_column(procedures_fields, ["Procedure_ID", "Diagnostic_Procedure_ID", "ProcedureID", "ID"])
    proc_name_col = find_column(procedures_fields, ["Procedure_Name", "ProcedureName", "Diagnostic_Procedure", "Name"])
    proc_comp_fk = find_column(procedures_fields, ["Component_ID", "ComponentID"])

    result_id_col = find_column(results_fields, ["Result_ID", "Diagnostic_Result_ID", "ResultID", "ID"])
    result_name_col = find_column(results_fields, ["Result_Name", "ResultName", "Diagnostic_Result", "Name"])
    result_proc_fk = find_column(results_fields, ["Procedure_ID", "ProcedureID", "Diagnostic_Procedure_ID"])

    required = {
        "Vehicle_Systems.csv": [("System ID", sys_id_col), ("System name", sys_name_col)],
        "Components.csv": [("Component ID", comp_id_col), ("Component name", comp_name_col)],
        "Symptoms.csv": [("Symptom ID", sym_id_col), ("Symptom name", sym_name_col)],
        "Diagnostic_Procedures.csv": [("Procedure ID", proc_id_col), ("Procedure name", proc_name_col)],
        "Diagnostic_Results.csv": [("Result ID", result_id_col), ("Result name", result_name_col)],
    }
    for filename, columns in required.items():
        missing = [label for label, col in columns if not col]
        if missing:
            raise ValueError(
                f"{filename} is missing expected column(s): {', '.join(missing)}. "
                f"Check the header row and update the aliases in the script if needed."
            )

    output = []
    warnings = []

    # 1) Vehicle System -> Component (foreign key in Components)
    systems_by_id = {
        get_value(row, sys_id_col): get_value(row, sys_name_col)
        for row in systems
    }
    if comp_sys_fk:
        for row in components:
            parent_id = get_value(row, comp_sys_fk)
            add_relationship(
                output, parent_id, systems_by_id.get(parent_id, ""),
                "hasComponent",
                get_value(row, comp_id_col), get_value(row, comp_name_col),
                "Direct: Components.System_ID references Vehicle_Systems.System_ID"
            )
    else:
        warnings.append("Components.csv has no System_ID column; hasComponent links were skipped.")

    # 2) Component -> Symptom (only if Symptoms contains Component_ID)
    components_by_id = {
        get_value(row, comp_id_col): get_value(row, comp_name_col)
        for row in components
    }
    if sym_comp_fk:
        for row in symptoms:
            parent_id = get_value(row, sym_comp_fk)
            add_relationship(
                output, parent_id, components_by_id.get(parent_id, ""),
                "hasSymptom",
                get_value(row, sym_id_col), get_value(row, sym_name_col),
                "Direct: Symptoms.Component_ID references Components.Component_ID"
            )
    else:
        warnings.append(
            "Symptoms.csv has no Component_ID column; hasSymptom links were skipped. "
            "Do not guess these links from symptom wording."
        )

    # 3) Component -> Diagnostic Procedure (only if Procedures contains Component_ID)
    if proc_comp_fk:
        for row in procedures:
            parent_id = get_value(row, proc_comp_fk)
            add_relationship(
                output, parent_id, components_by_id.get(parent_id, ""),
                "hasDiagnosticProcedure",
                get_value(row, proc_id_col), get_value(row, proc_name_col),
                "Direct: Diagnostic_Procedures.Component_ID references Components.Component_ID"
            )
    else:
        warnings.append(
            "Diagnostic_Procedures.csv has no Component_ID column; "
            "hasDiagnosticProcedure links were skipped."
        )

    # 4) Diagnostic Procedure -> Diagnostic Result
    procedures_by_id = {
        get_value(row, proc_id_col): get_value(row, proc_name_col)
        for row in procedures
    }
    if result_proc_fk:
        for row in results:
            parent_id = get_value(row, result_proc_fk)
            add_relationship(
                output, parent_id, procedures_by_id.get(parent_id, ""),
                "producesResult",
                get_value(row, result_id_col), get_value(row, result_name_col),
                "Direct: Diagnostic_Results.Procedure_ID references Diagnostic_Procedures.Procedure_ID"
            )
    else:
        warnings.append(
            "Diagnostic_Results.csv has no Procedure_ID column; producesResult links were skipped."
        )

    headers = ["From_ID", "From_Entity", "Relationship", "To_ID", "To_Entity", "Evidence"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(output)

    print(f"Done. Created: {output_path}")
    print(f"Relationships written: {len(output)}")
    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print(f"- {warning}")
        print(
            "\nSome links may be absent because the corresponding foreign-key "
            "column is not present in your CSV files. This is intentional: "
            "the script does not invent relationships."
        )


if __name__ == "__main__":
    main()
