#!/usr/bin/env python3
"""
Generate five CSV files from the Automotive Faults JSON dataset.

Usage:
    python generate_car_fault_csvs.py automotive_faults_aktc_obike_et_al.json

The original JSON file is read only; it is never modified.
Expected JSON fields:
    category, subcategory, symptoms, diagnosis_steps
Each diagnosis_steps item may contain:
    step, result (a list of possible findings)
"""

import csv
import json
import sys
from pathlib import Path


def clean_text(value):
    """Convert a value to clean text without changing the source JSON."""
    if value is None:
        return ""
    return str(value).strip()


def as_list(value):
    """Return a list when the JSON value is a list; otherwise an empty list."""
    return value if isinstance(value, list) else []


def write_csv(path, headers, rows):
    # utf-8-sig makes the files open correctly in Microsoft Excel.
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def generate(json_path, output_dir):
    with json_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, dict):
        # Support a common wrapper shape such as {"records": [...]}
        for key in ("records", "data", "faults"):
            if isinstance(data.get(key), list):
                data = data[key]
                break

    if not isinstance(data, list):
        raise ValueError("The JSON root must be a list of records.")

    systems = []
    components = []
    symptoms = []
    procedures = []
    results = []

    # Dictionaries prevent duplicate rows and keep IDs consistent.
    system_ids = {}
    component_ids = {}
    symptom_ids = {}
    procedure_ids = {}
    result_ids = {}

    for record in data:
        if not isinstance(record, dict):
            continue

        system_name = clean_text(record.get("category"))
        component_name = clean_text(record.get("subcategory"))

        if not system_name:
            system_name = "Uncategorized"

        if system_name not in system_ids:
            system_id = f"SYS{len(system_ids) + 1:03d}"
            system_ids[system_name] = system_id
            systems.append({
                "System_ID": system_id,
                "System_Name": system_name,
            })
        system_id = system_ids[system_name]

        component_id = ""
        if component_name:
            component_key = (system_id, component_name)
            if component_key not in component_ids:
                component_id = f"C{len(component_ids) + 1:03d}"
                component_ids[component_key] = component_id
                components.append({
                    "Component_ID": component_id,
                    "Component_Name": component_name,
                    "System_ID": system_id,
                })
            else:
                component_id = component_ids[component_key]

        for symptom in as_list(record.get("symptoms")):
            symptom_name = clean_text(symptom)
            if not symptom_name:
                continue
            symptom_key = (component_id, symptom_name)
            if symptom_key not in symptom_ids:
                symptom_id = f"SY{len(symptom_ids) + 1:03d}"
                symptom_ids[symptom_key] = symptom_id
                symptoms.append({
                    "Symptom_ID": symptom_id,
                    "Symptom_Name": symptom_name,
                    "Component_ID": component_id,
                })

        for procedure in as_list(record.get("diagnosis_steps")):
            if not isinstance(procedure, dict):
                continue

            procedure_name = clean_text(procedure.get("step"))
            if not procedure_name:
                continue

            procedure_key = (component_id, procedure_name)
            if procedure_key not in procedure_ids:
                procedure_id = f"D{len(procedure_ids) + 1:03d}"
                procedure_ids[procedure_key] = procedure_id
                procedures.append({
                    "Procedure_ID": procedure_id,
                    "Procedure_Name": procedure_name,
                    "Component_ID": component_id,
                })
            else:
                procedure_id = procedure_ids[procedure_key]

            for result in as_list(procedure.get("result")):
                result_name = clean_text(result)
                if not result_name:
                    continue

                result_key = (procedure_id, result_name)
                if result_key not in result_ids:
                    result_id = f"R{len(result_ids) + 1:03d}"
                    result_ids[result_key] = result_id
                    results.append({
                        "Result_ID": result_id,
                        "Result_Name": result_name,
                        "Procedure_ID": procedure_id,
                    })

    output_dir.mkdir(parents=True, exist_ok=True)

    write_csv(output_dir / "Vehicle_Systems.csv",
              ["System_ID", "System_Name"], systems)
    write_csv(output_dir / "Components.csv",
              ["Component_ID", "Component_Name", "System_ID"], components)
    write_csv(output_dir / "Symptoms.csv",
              ["Symptom_ID", "Symptom_Name", "Component_ID"], symptoms)
    write_csv(output_dir / "Diagnostic_Procedures.csv",
              ["Procedure_ID", "Procedure_Name", "Component_ID"], procedures)
    write_csv(output_dir / "Diagnostic_Results.csv",
              ["Result_ID", "Result_Name", "Procedure_ID"], results)

    print("Finished. Five CSV files were created in:")
    print(output_dir.resolve())
    print(f"Systems: {len(systems)}")
    print(f"Components: {len(components)}")
    print(f"Symptoms: {len(symptoms)}")
    print(f"Diagnostic procedures: {len(procedures)}")
    print(f"Diagnostic results: {len(results)}")
    print("\\nNote: Results are recorded as diagnostic findings from the JSON.")
    print("They are not automatically interpreted as confirmed faults or repairs.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_car_fault_csvs.py <input_json> [output_folder]")
        raise SystemExit(1)

    input_file = Path(sys.argv[1])
    output_folder = Path(sys.argv[2]) if len(sys.argv) >= 3 else Path("car_fault_csv_output")

    if not input_file.is_file():
        print(f"Error: JSON file not found: {input_file}")
        raise SystemExit(1)

    try:
        generate(input_file, output_folder)
    except (json.JSONDecodeError, OSError, ValueError) as error:
        print(f"Error: {error}")
        raise SystemExit(1)
