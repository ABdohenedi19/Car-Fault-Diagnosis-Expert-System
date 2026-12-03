# Car Fault Diagnosis Expert System

An ontology-based expert system for diagnosing possible vehicle faults from user-reported symptoms. The project aims to organize automotive domain knowledge, connect symptoms with diagnostic procedures and possible findings, and provide explainable diagnostic suggestions.

> **Current status:** Dataset analysis and relationship extraction are completed. Ontology development in Protégé is the next stage.

## Project Goals

The system is intended to:

- Accept symptoms reported by a vehicle owner.
- Identify possible fault areas for further investigation.
- Suggest relevant diagnostic procedures.
- Present possible diagnostic findings.
- Provide explainable recommendations based on the knowledge represented in the system.

A possible repair or solution recommendation will be added only when it is supported by a reliable knowledge source or explicitly defined diagnostic rules.

## Planned Technology Stack

| Technology | Planned responsibility |
|---|---|
| Protégé | Create and validate the OWL ontology |
| Neo4j | Store and query the knowledge graph |
| Python | Implement the inference engine and integrate project components |
| PostgreSQL | Store application data and diagnosis history |
| Streamlit | Build the user interface |

## Dataset

The initial domain knowledge was collected from:

**Automotive Faults Dataset for Diagnostic and Maintenance Systems**  
Source: [Zenodo record 15626055](https://zenodo.org/records/15626055)

The dataset was downloaded as a JSON file:

`automotive_faults_aktc_obike_et_al.json`

The record also provides four diagnostic flowcharts:

- `brake_faults_flowchart.png`
- `electrical_faults_flowchart.png`
- `engine_overheating_flowchart.png`
- `transmission_faults_flowchart.png`

### Dataset structure

The JSON records contain the following main fields:

| Field | Description |
|---|---|
| `category` | Vehicle system or fault category |
| `subcategory` | Component or diagnostic topic within the category |
| `symptoms` | List of symptoms associated with the record |
| `diagnosis_steps` | List of diagnostic steps |
| `step` | Name or description of a diagnostic procedure |
| `result` | Possible findings returned by that procedure |

**Data limitation:** The inspected JSON structure does not contain a dedicated repair/solution field. Therefore, diagnostic findings are not automatically treated as confirmed faults or repair recommendations. Additional repair knowledge must be researched and documented separately before it is added to the knowledge base.

## Data Preparation

The original JSON file was kept unchanged. Python scripts were used to transform and organize its content into CSV files for analysis.

The prepared data is organized into these files:

| File | Purpose |
|---|---|
| `Vehicle_Systems.csv` | Vehicle systems/categories |
| `Components.csv` | Components or subcategories and their system IDs |
| `Symptoms.csv` | Symptoms |
| `Diagnostic_Procedures.csv` | Diagnostic steps |
| `Diagnostic_Results.csv` | Possible findings for diagnostic procedures |
| `Relationships.csv` | Links between entities, where supported by the available IDs |

The CSV files are an analysis and organization layer. They do not replace the original JSON source.

## Relationship Analysis

The relationship analysis identifies how the main entities are connected. The current relationship model includes:

| Source entity | Relationship | Target entity |
|---|---|---|
| Vehicle System | `hasComponent` | Component |
| Component | `hasSymptom` | Symptom |
| Component | `hasDiagnosticProcedure` | Diagnostic Procedure |
| Diagnostic Procedure | `producesResult` | Diagnostic Result |

These are the initial relationships to be validated against the prepared CSV data.

- **Direct relationship:** Supported by an explicit ID reference or association in the prepared data.
- **Inferred relationship:** Suggested by domain interpretation, but not explicitly represented by the source data.
- **External relationship:** Supported by a separate, documented knowledge source.

The relationship-generation script only creates links when it can find the required IDs and matching columns. Missing links are reported as warnings rather than guessed.

## Repository Structure

The repository can be organized as follows:

```text
Car-Fault-Diagnosis-Expert-System/
│
├── README.md
│
└── Data/
    ├── automotive_faults_aktc_obike_et_al.json
    ├── brake_faults_flowchart.png
    ├── electrical_faults_flowchart.png
    ├── engine_overheating_flowchart.png
    ├── transmission_faults_flowchart.png
    ├── generate_car_fault_csvs.py
    │
    └── car_fault_csv_output/
        ├── Components.csv
        ├── Diagnostic_Procedures.csv
        ├── Diagnostic_Results.csv
        ├── Relationships.csv
        ├── Relationships_Generator.py
        ├── Symptoms.csv
        └── Vehicle_Systems.csv

# An Ontology/ folder will be added when Protégé development begins.
```

If your local folders currently have a slightly different arrangement, either adjust the files to match this structure or update this section to reflect the actual repository.

## Work Completed

- [x] Selected an automotive fault diagnosis dataset.
- [x] Downloaded and inspected the source JSON file.
- [x] Identified the main fields and data structure.
- [x] Created Python-based CSV extraction for the dataset.
- [x] Generated five CSV files to organize systems, components, symptoms, procedures, and results.
- [x] Analyzed the entity relationships.
- [x] Generated `Relationships.csv` using Python and available ID references.
- [ ] Build the OWL ontology in Protégé.
- [ ] Define classes, subclasses, object properties, and data properties.
- [ ] Add individuals and logical restrictions where appropriate.
- [ ] Run an OWL reasoner and validate the ontology.
- [ ] Integrate the ontology with Neo4j and the Python inference engine.

## Data Source and Attribution

The initial dataset is published on Zenodo:

[Automotive Faults Dataset for Diagnostic and Maintenance Systems](https://zenodo.org/records/15626055)

The Zenodo record indicates a **Creative Commons Attribution 4.0 International (CC BY 4.0)** license. Retain the source attribution and review the record's license terms when redistributing the dataset or derived material.

## Next Stage: Ontology Development

The next development stage is to use the reviewed entities and relationships to build the OWL ontology in Protégé.

The ontology will define the domain concepts and their semantics. It will then be validated with an OWL reasoner before being prepared for knowledge-graph integration.
