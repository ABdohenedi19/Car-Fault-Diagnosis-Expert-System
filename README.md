# Car Fault Diagnosis Expert System

An ontology-based expert system for diagnosing possible vehicle faults from user-reported symptoms. The project organizes automotive domain knowledge, connects symptoms with diagnostic procedures and possible findings, and provides a foundation for explainable diagnostic suggestions.

## Project Overview

The **Car Fault Diagnosis Expert System** aims to help identify possible vehicle fault areas based on symptoms reported by users.

The system represents automotive knowledge through an OWL ontology and a Neo4j knowledge graph. These components organize relationships between vehicle systems, components, symptoms, diagnostic procedures, and possible diagnostic results.

The project is being developed in stages, starting with data preparation and knowledge representation, followed by graph database development and the future implementation of a diagnostic inference engine.

## Project Goals

- Accept symptoms reported by a vehicle owner.
- Identify possible fault areas for further investigation.
- Suggest relevant diagnostic procedures.
- Present possible diagnostic findings.
- Provide explainable recommendations based on the knowledge represented in the system.

A possible repair or solution recommendation will be added only when supported by a reliable knowledge source or explicitly defined diagnostic rules.

## Technology Stack

| Technology | Responsibility |
|---|---|
| Python | Data processing and future diagnostic inference engine |
| RDFLib | Programmatic OWL ontology generation |
| OWL / RDF/XML | Knowledge representation |
| WebProtégé | Ontology editing and visualization |
| Neo4j | Knowledge graph storage and querying |
| Cypher | Querying the Neo4j knowledge graph |
| PostgreSQL | Application data and diagnosis history |
| Streamlit | Planned user interface |

## Dataset

The initial domain knowledge was collected from:

**Automotive Faults Dataset for Diagnostic and Maintenance Systems**

Source: [Zenodo – Record 15626055](https://zenodo.org/records/15626055)

The dataset was downloaded as a JSON file:

`automotive_faults_aktc_obike_et_al.json`

The record also provides four diagnostic flowcharts:

- `brake_faults_flowchart.png`
- `electrical_faults_flowchart.png`
- `engine_overheating_flowchart.png`
- `transmission_faults_flowchart.png`

### Dataset Structure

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

The original JSON file was kept unchanged. Python scripts were used to transform and organize its content into CSV files.

The prepared data is organized into:

| File | Purpose |
|---|---|
| `Vehicle_Systems.csv` | Vehicle systems and categories |
| `Components.csv` | Components or subcategories and their system IDs |
| `Symptoms.csv` | Symptoms |
| `Diagnostic_Procedures.csv` | Diagnostic steps |
| `Diagnostic_Results.csv` | Possible findings |
| `Relationships.csv` | Connections between entities |

The CSV files provide a structured representation of the original dataset and are used during ontology and knowledge graph development.

## Relationship Analysis

The initial knowledge model includes four main relationships:

| Source Entity | Relationship | Target Entity |
|---|---|---|
| Vehicle System | `hasComponent` | Component |
| Component | `hasSymptom` | Symptom |
| Component | `hasDiagnosticProcedure` | Diagnostic Procedure |
| Diagnostic Procedure | `producesResult` | Diagnostic Result |

The relationships were organized in `Relationships.csv` and used during OWL ontology generation and knowledge graph preparation.

Relationships are classified according to their evidence:

- **Direct relationship:** Supported by an explicit ID reference or association in the prepared data.
- **Inferred relationship:** Suggested by domain interpretation, but not explicitly represented by the source data.
- **External relationship:** Supported by a separate, documented knowledge source.

Missing references are reported rather than guessed.

## Ontology Development

The initial ontology was generated programmatically using **Python and RDFLib**, then imported into **WebProtégé** for editing and inspection.

### Main OWL Classes

The ontology contains five main classes:

| Class | Description |
|---|---|
| `VehicleSystem` | Represents a vehicle system |
| `Component` | Represents a component or diagnostic topic |
| `Symptom` | Represents a symptom reported or observed |
| `DiagnosticProcedure` | Represents a diagnostic test or procedure |
| `DiagnosticResult` | Represents a possible finding from a diagnostic procedure |

### Object Properties

Four main object properties were defined:

| Object Property | Domain | Range |
|---|---|---|
| `hasComponent` | `VehicleSystem` | `Component` |
| `hasSymptom` | `Component` | `Symptom` |
| `hasDiagnosticProcedure` | `Component` | `DiagnosticProcedure` |
| `producesResult` | `DiagnosticProcedure` | `DiagnosticResult` |

### Data Properties

The initial ontology also includes:

| Data Property | Domain | Range |
|---|---|---|
| `componentDescription` | `Component` | `xsd:string` |

### Individuals

The generated OWL ontology was imported into WebProtégé.

**Imported individuals: 902**

These individuals represent the entities extracted from the prepared data, including vehicle systems, components, symptoms, diagnostic procedures, and diagnostic results.

### Relationship Verification

The main relationships were visually inspected in WebProtégé.

For example:

`Cooling System` → `hasComponent` → `Engine Cooling System`

The `Engine Cooling System` individual was also inspected. Its connections included:

- Symptoms such as `Engine overheating` and `Temperature gauge in red zone`.
- Diagnostic procedures such as `Test thermostat operation` and `Check radiator for blockage or damage`.
- Possible findings such as `Faulty thermostat` and `Blocked/damaged radiator`.

This verified the expected connections in the inspected ontology example.

## Neo4j Graph Database Development

The Neo4j graph database implementation has been completed as a separate project component.

The purpose of this stage is to represent the automotive knowledge in graph form, making it possible to navigate and query relationships between the different entities.

The graph database is based on the same main knowledge structure used in the ontology:

```text
VehicleSystem
    |
    | hasComponent
    v
Component
    |                    |
    | hasSymptom         | hasDiagnosticProcedure
    v                    v
Symptom             DiagnosticProcedure
                            |
                            | producesResult
                            v
                     DiagnosticResult
```

### Main Graph Relationships

| Relationship | Description |
|---|---|
| `hasComponent` | Connects vehicle systems to their components |
| `hasSymptom` | Connects components to their associated symptoms |
| `hasDiagnosticProcedure` | Connects components to diagnostic procedures |
| `producesResult` | Connects diagnostic procedures to possible results |

The Neo4j implementation is maintained in the `Graph Database` directory.

This graph database provides the knowledge storage and querying layer for future integration with the Python diagnostic inference engine.

## Repository Structure

```text
Car-Fault-Diagnosis-Expert-System/
│
├── README.md
│
├── Data/
│   ├── automotive_faults_aktc_obike_et_al.json
│   ├── brake_faults_flowchart.png
│   ├── electrical_faults_flowchart.png
│   ├── engine_overheating_flowchart.png
│   ├── transmission_faults_flowchart.png
│   ├── generate_car_fault_csvs.py
│   │
│   └── car_fault_csv_output/
│       ├── Components.csv
│       ├── Diagnostic_Procedures.csv
│       ├── Diagnostic_Results.csv
│       ├── Relationships.csv
│       ├── Relationships_Generator.py
│       ├── Symptoms.csv
│       └── Vehicle_Systems.csv
│
├── Ontology/
│   ├── CarFaultDiagnosis.owl
│   └── generate_ontology.py
│
└── Graph Database/
    └── Neo4j implementation files
```

*Note: The Graph Database directory contains the implementation files provided by the Neo4j team member. The exact file names may vary.*

## Current Project Progress

### Completed

- [x] Selected the automotive fault diagnosis dataset.
- [x] Downloaded and inspected the source JSON file.
- [x] Identified the main dataset fields.
- [x] Created Python-based CSV extraction.
- [x] Generated structured CSV files.
- [x] Analyzed the entity relationships.
- [x] Generated `Relationships.csv`.
- [x] Created the initial OWL ontology using Python and RDFLib.
- [x] Defined the five main ontology classes.
- [x] Defined the initial object properties and data property.
- [x] Generated and imported 902 individuals into WebProtégé.
- [x] Inspected the main ontology relationships.
- [x] Developed the Neo4j graph database.
- [x] Added the Neo4j implementation to the project repository.

### Remaining Work
- [ ] Develop the Python diagnostic inference engine.
- [ ] Integrate the inference engine with the Neo4j knowledge graph.
- [ ] Integrate PostgreSQL for diagnosis history and application data.
- [ ] Develop the Streamlit user interface.
- [ ] Test the complete diagnostic workflow.



## Data Source and Attribution

The initial dataset is published on Zenodo:

[Automotive Faults Dataset for Diagnostic and Maintenance Systems](https://zenodo.org/records/15626055)

The Zenodo record indicates a **Creative Commons Attribution 4.0 International (CC BY 4.0)** license.

The original dataset should be properly attributed when redistributing or using derived material, in accordance with the license terms.

The initial dataset is published on Zenodo:

[Automotive Faults Dataset for Diagnostic and Maintenance Systems](https://zenodo.org/records/15626055)

The Zenodo record indicates a **Creative Commons Attribution 4.0 International (CC BY 4.0)** license. Retain the source attribution and review the record's license terms when redistributing the dataset or derived material.
