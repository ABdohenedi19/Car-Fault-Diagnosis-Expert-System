# Knowledge Graph Schema (Neo4j)

Built from the CSV files in `Data/car_fault_csv_output/`. Names and IDs are unchanged from the CSV/OWL files.

## Nodes
| Label | Source file | Count | Properties |
|---|---|---|---|
| VehicleSystem | Vehicle_Systems.csv | 13 | id (SYSxxx), name, uri |
| Component | Components.csv | 99 | id (Cxxx), name, uri |
| Symptom | Symptoms.csv | 196 | id (SYxxx), name, uri |
| DiagnosticProcedure | Diagnostic_Procedures.csv | 198 | id (Dxxx), name, uri |
| DiagnosticResult | Diagnostic_Results.csv | 396 | id (Rxxx), name, uri |

Total: 902 nodes, which matches the 902 Individuals in the OWL file.
`uri` = `http://example.org/car-fault-diagnosis#<id>`, the same IRI as in `CarFaultDiagnosis.owl`.
Each label has a uniqueness constraint on `id`.

## Relationships
| Type | From -> To | Count |
|---|---|---|
| hasComponent | VehicleSystem -> Component | 99 |
| hasSymptom | Component -> Symptom | 196 |
| hasDiagnosticProcedure | Component -> DiagnosticProcedure | 198 |
| producesResult | DiagnosticProcedure -> DiagnosticResult | 396 |

Total: 889, equal to the rows in `Relationships.csv`.

```
(VehicleSystem)-[:hasComponent]->(Component)-[:hasSymptom]->(Symptom)
                                 (Component)-[:hasDiagnosticProcedure]->(DiagnosticProcedure)-[:producesResult]->(DiagnosticResult)
```

## Notes for the team
- **Always use `id` to identify a node, never `name`.** 24 symptom names, 7 procedure names and 1 component name appear more than once, under different components. Those are separate nodes.
- Every component has a system, at least one symptom and at least one procedure. Every symptom, procedure and result has exactly one parent. Queries E1-E6 in `queries.cypher` check this.
- Only the class structure and the relationships are imported. OWL axioms and restrictions are not, so reasoning stays in Protege and in the Python engine.
- There is no Solution/repair node yet, because the source dataset has none.
