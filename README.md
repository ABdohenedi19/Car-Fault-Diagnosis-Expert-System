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
| `step` | Name or

## Next Stage: Ontology Development

The next development stage is to use the reviewed entities and relationships to build the OWL ontology in Protégé.

The ontology will define the domain concepts and their semantics. It will then be validated with an OWL reasoner before being prepared for knowledge-graph integration.
