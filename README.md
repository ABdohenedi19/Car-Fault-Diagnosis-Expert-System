# Car Fault Diagnosis Expert System

An ontology-based expert system for diagnosing possible vehicle faults from user-reported symptoms. The project aims to organize automotive domain knowledge, connect symptoms with diagnostic procedures and possible findings, and provide explainable diagnostic suggestions.

> **Current status:** Dataset analysis, CSV preparation, relationship extraction, and initial OWL ontology development have been completed. The ontology has been imported into WebProtégé and its main relationships have been visually verified. Logical restrictions and reasoning are the next stages.

## Project Goals

The system is intended to:

- Accept symptoms reported by a vehicle owner.
- Identify possible fault areas for further investigation.
- Suggest relevant diagnostic procedures.
- Present possible diagnostic findings.
- Provide explainable recommendations based on the knowledge represented in the system.

A possible repair or solution recommendation will be added only when it is supported by a reliable knowledge source or explicitly defined diagnostic rules.

## Planned Technology Stack

| Technology | Responsibility |
|---|---|
| Protégé / WebProtégé | Create and validate the OWL ontology |
| RDFLib (Python) | Generate the initial OWL ontology from structured CSV data |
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

The relationship analysis identifies how the main entities are connected.

The initial relationship model includes:

| Source entity | Relationship | Target entity |
|---|---|---|
| Vehicle System | `hasComponent` | Component |
| Component | `hasSymptom` | Symptom |
| Component | `hasDiagnosticProcedure` | Diagnostic Procedure |
| Diagnostic Procedure | `producesResult` | Diagnostic Result |

The relationships were organized in `Relationships.csv` and used during OWL ontology generation.

- **Direct relationship:** Supported by an explicit ID reference or association in the prepared data.
- **Inferred relationship:** Suggested by domain interpretation, but not explicitly represented by the source data.
- **External relationship:** Supported by a separate, documented knowledge source.

The relationship-generation process checks entity IDs before creating links. Missing references are reported as warnings rather than guessed.

## Ontology Development

The initial ontology was generated programmatically using **Python and RDFLib**, then imported into **WebProtégé** for inspection and validation.

### Main OWL Classes

The ontology currently contains five main classes:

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

These properties represent the connections between the main ontology entities.

### Data Properties

The initial ontology also includes:

| Data Property | Domain | Range |
|---|---|---|
| `componentDescription` | `Component` | `xsd:string` |

### Individuals

The generated OWL ontology was successfully imported into WebProtégé.

**Current imported individuals: 902**

These individuals represent the entities extracted from the prepared CSV files, including vehicle systems, components, symptoms, diagnostic procedures, and diagnostic results.

### Relationship Verification

The main relationships were visually inspected in WebProtégé.

For example:

`Cooling System` → `hasComponent` → `Engine Cooling System`

The `Engine Cooling System` individual was also inspected in the ontology graph. Its connections included:

- Symptoms such as `Engine overheating` and `Temperature gauge in red zone`.
- Diagnostic procedures such as `Test thermostat operation` and `Check radiator for blockage or damage`.
- Possible diagnostic findings such as `Faulty thermostat` and `Blocked/damaged radiator`.

This confirms that the imported ontology contains the expected connections for the inspected example. Further logical validation is still required.

### Current Ontology Development Status

- [x] Created the five main OWL classes.
- [x] Defined the initial object properties.
- [x] Defined the initial data property.
- [x] Generated OWL individuals from CSV data.
- [x] Generated object property assertions from the prepared relationships and entity references.
- [x] Exported the ontology as an OWL file.
- [x] Imported the OWL file into WebProtégé.
- [x] Verified the imported individuals and inspected the main relationships.
- [ ] Define logical restrictions and class axioms.
- [ ] Run an OWL reasoner.
- [ ] Check ontology consistency and review inferred results.

## Repository Structure

The repository is organized as follows:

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
└── Ontology/
    ├── CarFaultDiagnosis.owl
    └── generate_ontology.py
```

*Note: The structure above represents the intended organization. Adjust file paths and names to match the actual repository contents.*

## Work Completed

- [x] Selected an automotive fault diagnosis dataset.
- [x] Downloaded and inspected the source JSON file.
- [x] Identified the main fields and data structure.
- [x] Created Python-based CSV extraction for the dataset.
- [x] Generated five CSV files to organize systems, components, symptoms, procedures, and results.
- [x] Analyzed the entity relationships.
- [x] Generated `Relationships.csv` using Python and available ID references.
- [x] Created the initial OWL ontology using Python and RDFLib.
- [x] Defined the five main ontology classes.
- [x] Created the initial object properties and data property.
- [x] Generated and imported 902 individuals into WebProtégé.
- [x] Verified the main object property relationships visually.
- [ ] Define logical restrictions and class axioms.
- [ ] Run an OWL reasoner and validate ontology consistency.
- [ ] Refine the ontology based on reasoning results.
- [ ] Integrate the ontology with Neo4j and the Python inference engine.
- [ ] Develop the Streamlit user interface.

## Data Source and Attribution

The initial dataset is published on Zenodo:

[Automotive Faults Dataset for Diagnostic and Maintenance Systems](https://zenodo.org/records/15626055)

The Zenodo record indicates a **Creative Commons Attribution 4.0 International (CC BY 4.0)** license. Retain the source attribution and review the record's license terms when redistributing the dataset or derived material.
