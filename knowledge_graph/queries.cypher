// ===== Car Fault Diagnosis Knowledge Graph - Cypher queries =====
// Labels: VehicleSystem, Component, Symptom, DiagnosticProcedure, DiagnosticResult
// Properties: id, name, uri
// Relationships: hasComponent, hasSymptom, hasDiagnosticProcedure, producesResult

// ---------- A. Browse ----------
// A1. All systems
MATCH (s:VehicleSystem) RETURN s.id, s.name ORDER BY s.id;

// A2. Components of a system
MATCH (s:VehicleSystem {name: 'Cooling System'})-[:hasComponent]->(c:Component)
RETURN c.id, c.name ORDER BY c.id;

// ---------- B. Everything about one component ----------
// B1. Symptoms of a component
MATCH (c:Component {name: 'Engine Cooling System'})-[:hasSymptom]->(sy:Symptom)
RETURN sy.id, sy.name ORDER BY sy.id;

// B2. Procedures and their possible results
MATCH (c:Component {name: 'Engine Cooling System'})-[:hasDiagnosticProcedure]->(p:DiagnosticProcedure)
OPTIONAL MATCH (p)-[:producesResult]->(r:DiagnosticResult)
RETURN p.id, p.name, collect(r.name) AS possible_results ORDER BY p.id;

// B3. Full path System -> Component -> Symptom
MATCH path = (s:VehicleSystem)-[:hasComponent]->(c:Component)-[:hasSymptom]->(sy:Symptom)
WHERE c.name = 'Engine Cooling System'
RETURN path;

// B4. Full path System -> Component -> Procedure -> Result
MATCH path = (s:VehicleSystem)-[:hasComponent]->(c:Component)
             -[:hasDiagnosticProcedure]->(p:DiagnosticProcedure)-[:producesResult]->(r:DiagnosticResult)
WHERE c.name = 'Engine Cooling System'
RETURN path;

// B5. One-row summary per component (parameter: $component_id)
MATCH (s:VehicleSystem)-[:hasComponent]->(c:Component {id: $component_id})
RETURN s.name AS system, c.name AS component,
       [(c)-[:hasSymptom]->(sy) | sy.name] AS symptoms,
       [(c)-[:hasDiagnosticProcedure]->(p) |
          {procedure: p.name, results: [(p)-[:producesResult]->(r) | r.name]}] AS procedures;

// ---------- C. Search by symptom (what the engine will need) ----------
// C1. Which components show a symptom? (partial text match)
MATCH (s:VehicleSystem)-[:hasComponent]->(c:Component)-[:hasSymptom]->(sy:Symptom)
WHERE toLower(sy.name) CONTAINS toLower($symptom_text)
RETURN s.name AS system, c.name AS component, sy.id AS symptom_id, sy.name AS symptom
ORDER BY system, component;

// C2. Given several selected symptoms, rank components by number of matches
//     $symptom_ids example: ['SY001','SY002']
MATCH (c:Component)-[:hasSymptom]->(sy:Symptom)
WHERE sy.id IN $symptom_ids
WITH c, collect(sy.name) AS matched, count(sy) AS score
MATCH (s:VehicleSystem)-[:hasComponent]->(c)
RETURN s.name AS system, c.name AS component, score, matched
ORDER BY score DESC, component;

// C3. For the top components of C2: procedures to run and possible results
MATCH (c:Component)-[:hasSymptom]->(sy:Symptom)
WHERE sy.id IN $symptom_ids
WITH DISTINCT c
MATCH (c)-[:hasDiagnosticProcedure]->(p:DiagnosticProcedure)
OPTIONAL MATCH (p)-[:producesResult]->(r:DiagnosticResult)
RETURN c.name AS component, p.name AS procedure, collect(r.name) AS possible_results
ORDER BY component, procedure;

// C4. Reverse lookup: procedure -> where it is used
MATCH (c:Component)-[:hasDiagnosticProcedure]->(p:DiagnosticProcedure)
WHERE toLower(p.name) CONTAINS toLower($procedure_text)
RETURN c.name AS component, p.id, p.name;

// ---------- D. Statistics ----------
// D1. Node counts per label
MATCH (n) RETURN labels(n)[0] AS label, count(*) AS total ORDER BY label;

// D2. Relationship counts per type
MATCH ()-[r]->() RETURN type(r) AS rel, count(*) AS total ORDER BY rel;

// D3. Size of each system
MATCH (s:VehicleSystem)-[:hasComponent]->(c:Component)
OPTIONAL MATCH (c)-[:hasSymptom]->(sy)
WITH s, c, count(sy) AS symptoms
RETURN s.name AS system, count(c) AS components, sum(symptoms) AS symptoms
ORDER BY components DESC;

// ---------- E. Quality checks (each should return 0 rows / 0) ----------
// E1. Components with no system
MATCH (c:Component) WHERE NOT ()-[:hasComponent]->(c) RETURN c.id, c.name;
// E2. Components with no symptom or no procedure
MATCH (c:Component) WHERE NOT (c)-[:hasSymptom]->() OR NOT (c)-[:hasDiagnosticProcedure]->() RETURN c.id, c.name;
// E3. Symptoms not owned by exactly one component
MATCH (sy:Symptom) OPTIONAL MATCH (c:Component)-[:hasSymptom]->(sy)
WITH sy, count(c) AS owners WHERE owners <> 1 RETURN sy.id, sy.name, owners;
// E4. Procedures without results / without exactly one component
MATCH (p:DiagnosticProcedure)
OPTIONAL MATCH (c:Component)-[:hasDiagnosticProcedure]->(p)
OPTIONAL MATCH (p)-[:producesResult]->(r)
WITH p, count(DISTINCT c) AS comps, count(DISTINCT r) AS results
WHERE comps <> 1 OR results = 0 RETURN p.id, p.name, comps, results;
// E5. Results not attached to exactly one procedure
MATCH (r:DiagnosticResult) OPTIONAL MATCH (p)-[:producesResult]->(r)
WITH r, count(p) AS procs WHERE procs <> 1 RETURN r.id, r.name, procs;
// E6. Relationships between wrong node types (should be empty)
MATCH (a)-[r]->(b)
WHERE NOT ( (type(r)='hasComponent' AND a:VehicleSystem AND b:Component)
         OR (type(r)='hasSymptom' AND a:Component AND b:Symptom)
         OR (type(r)='hasDiagnosticProcedure' AND a:Component AND b:DiagnosticProcedure)
         OR (type(r)='producesResult' AND a:DiagnosticProcedure AND b:DiagnosticResult) )
RETURN a.id, type(r), b.id;
