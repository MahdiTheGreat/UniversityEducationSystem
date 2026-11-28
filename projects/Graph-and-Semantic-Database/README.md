# University Education System — Graph & Semantic Database

[![RDF / OWL](https://img.shields.io/badge/Semantic%20Web-RDF%20%7C%20OWL%20%7C%20Turtle-blue.svg)](https://www.w3.org/standards/semanticweb/)
[![SPARQL](https://img.shields.io/badge/Query%20Language-SPARQL%201.1-purple.svg)](https://www.w3.org/TR/sparql11-query/)
[![Neo4j](https://img.shields.io/badge/Graph%20Database-Neo4j%20Cypher-008CC1.svg)](https://neo4j.com/)
[![Python](https://img.shields.io/badge/ETL-Python%20%7C%20RDFLib-darkgreen.svg)](https://rdflib.readthedocs.io/)

A multi-model comparative graph and semantic database implementation for a comprehensive **University Education System**. This project models university operations—including academic programmes, departmental divisions, course instances, student registrations, teaching assistantships, faculty workload allocations, and reported hours—across two leading graph paradigms:

1. **Semantic Web & Knowledge Graphs (RDF / OWL / SPARQL):** Formal ontology design, relationship attribute reification, automated RDF triple generation, and expressive SPARQL analytical querying.
2. **Labeled Property Graphs (Neo4j / Cypher):** Native property graph modeling with attributed relationships, schema mapping, and declarative pattern-matching Cypher queries.

---

## Table of Contents
- [Domain & Data Model](#domain--data-model)
- [Conceptual E-R Diagram](#conceptual-e-r-diagram)
- [Paradigm 1: Semantic Web & RDF Knowledge Graph](#paradigm-1-semantic-web--rdf-knowledge-graph)
  - [Ontology Design & Reification Decisions](#ontology-design--reification-decisions)
  - [RDF Data Generation Pipeline](#rdf-data-generation-pipeline)
  - [SPARQL Analytical Queries](#sparql-analytical-queries)
- [Paradigm 2: Neo4j Labeled Property Graph](#paradigm-2-neo4j-labeled-property-graph)
  - [Graph Schema & Edge Attributions](#graph-schema--edge-attributions)
  - [Data Ingestion Architecture](#data-ingestion-architecture)
  - [Cypher Analytical Queries](#cypher-analytical-queries)
- [Comparative Query Benchmark (SPARQL vs. Cypher)](#comparative-query-benchmark-sparql-vs-cypher)
- [Directory Structure](#directory-structure)
- [Getting Started & Execution](#getting-started--execution)

---

## Domain & Data Model

The database models the operational workflows of an academic institution:
- **Academic Hierarchy:** Departments supervise Divisions, which oversee Courses and house faculty.
- **Programmes & Curricula:** Academic Programmes (directed by Senior Teachers) include mandatory and elective Courses across specific academic years.
- **Course Instances:** Specific temporal course offerings identified by study period and academic year, examined by Senior Teachers and planned with student and teaching capacity.
- **Teaching & Workload Allocations:** Faculty members (Senior Teachers and Teaching Assistants) are assigned planned teaching hours and log actual reported hours per course instance.
- **Student Lifecycles:** Students enroll in Programmes and register for specific Course Instances with tracking of grading outcomes and academic statuses.

---

## Conceptual E-R Diagram

The domain model was formally specified through Entity-Relationship modeling, establishing entity boundaries, cardinality constraints, and weak entity dependencies:

![University E-R Diagram](diagrams/er_diagram.png)

### Key Architectural Assumptions:
- **Student & Staff Identifiers:** If a student serves as a Teaching Assistant, their institutional student identifier is linked to their teaching role to maintain reference consistency.
- **Enrollment vs. Graduation:** Graduation status is modeled as an attribute of the enrollment relationship rather than a static student attribute, supporting multi-programme degree pursuits.
- **Course Instance Reification:** Course instances represent temporal instances of abstract course catalog entries.

---

## Paradigm 1: Semantic Web & RDF Knowledge Graph

### Ontology Design & Reification Decisions
In W3C RDF and OWL ontologies, predicates (object properties) connect resource URIs but cannot directly hold data properties. To faithfully capture domain relationships that possess attributes, the ontology applies **relationship reification**:

1. **`Teaches` $\rightarrow$ `TeacherCourseHours`:** Instead of a direct predicate with attributes, a weak reified entity connects a `Teacher` via `uni:hasHours` to `TeacherCourseHours` (storing `uni:hasAssignedHours` and `uni:hasReportedHours`), which is allocated to `CourseInstance` via `uni:allocatedTo`.
2. **`isEnrolledIn` $\rightarrow$ `Enrollment`:** Reified to carry enrollment status, graduation indicators, and academic year bounds.
3. **`registeredTo` $\rightarrow$ `Registration`:** Reified to connect `Student` to `CourseInstance` while storing `uni:hasGrade` and `uni:hasStatus`.
4. **`Includes` $\rightarrow$ `CourseOffering`:** Reified to represent programme-course curriculum inclusions for specific academic years.

The complete ontology is formally declared in [ontology.ttl](semantic_web_rdf/ontology.ttl) under the namespace `http://www.semanticweb.org/university/`.

### RDF Data Generation Pipeline
An automated Python ETL engine ([rdf_data_generator.py](semantic_web_rdf/rdf_data_generator.py)) reads normalized source CSVs, maps records to ontology concepts using `rdflib`, and serializes the complete knowledge graph into Turtle format (`university_data.ttl`, containing ~45,000+ triples):

```bash
cd semantic_web_rdf
python rdf_data_generator.py
```

### SPARQL Analytical Queries
Analytical operations are expressed declaratively in [sparql_queries.rq](semantic_web_rdf/sparql_queries.rq). Users can run the automated execution suite via [sparql_executor.py](semantic_web_rdf/sparql_executor.py):

```bash
python sparql_executor.py
```

---

## Paradigm 2: Neo4j Labeled Property Graph

### Graph Schema & Edge Attributions
In contrast to RDF's binary triple constraints, Neo4j's **Labeled Property Graph (LPG)** model natively supports key-value attributes on relationships:
- Attributed relationship `[:TEACHES {assignedHours: 120, reportedHours: 110}]` directly connects `(Teacher)` and `(CourseInstance)`.
- Because Neo4j does not enforce ontological class inheritance hierarchies natively, teachers are labeled as `:SeniorTeacher` or `:TeachingAssistant` to support high-performance traversal indexing.

### Data Ingestion Architecture
Data ingestion is structured through pre-processed, joined CSV datasets in `neo4j_graph/data/` coordinated via the [Neo4j Data Importer Configuration](neo4j_graph/neo4j_data_importer_config.zip).

### Cypher Analytical Queries
All institutional queries are authored in [cypher_queries.cql](neo4j_graph/cypher_queries.cql), leveraging native graph pattern matching (`MATCH ... WHERE ... RETURN`).

---

## Comparative Query Benchmark (SPARQL vs. Cypher)

Below is an analytical comparison of how identical enterprise queries are structured across both paradigms:

| Analytical Question | SPARQL 1.1 Approach (`.rq`) | Neo4j Cypher Approach (`.cql`) |
| :--- | :--- | :--- |
| **1. Programme Directors & Departments** | Graph pattern matching across `Programme`, `SeniorTeacher`, and `Department` with URI binding. | `MATCH (n:SeniorTeacher)-[:DIRECTS]->(p:Programme)-[:DESIGNED_BY]->(d:Department)` |
| **2. TAs in Division D3-2 (SP2, 2023-2024)** | Traversal through reified `TeacherCourseHours` and `Division` filtered by `FILTER NOT EXISTS { ?t a uni:SeniorTeacher }`. | Direct multi-hop traversal `MATCH (ta:TeachingAssistant)-[:TEACHES]->(ci)-[:PLANNED_FOR]->(c)-[:OVERSEEN_BY]->(d:Division)`. |
| **3. Teachers with >120 Hours (Course 1015)** | Filters reified `uni:hasAssignedHours > 120` joined to course instance code. | Attributed relationship filter `WHERE t.assignedHours > 120 AND c.courseCode = 1015` unified across roles. |
| **4. Registered for I-910 but NOT I-911** | Negated subquery pattern using `FILTER NOT EXISTS { ?r2 uni:appliesTo uni:I-911 }`. | Graph absence check `WHERE NOT EXISTS { MATCH (s)-[:REGISTERED_TO]->(:CourseInstance {instanceId: "I-911"}) }`. |
| **5. Owned Courses per Programme** | Aggregate `GROUP BY ?programme` with `ORDER BY DESC(COUNT(?course))`. | `MATCH (c:Course) RETURN c.ownedBy, COUNT(c) ORDER BY COUNT(c) DESC`. |
| **6. Total Senior Teachers** | `SELECT (COUNT(DISTINCT ?seniorTeacher) AS ?count) WHERE { ?seniorTeacher a uni:SeniorTeacher }`. | Node label scan `MATCH (s:SeniorTeacher) RETURN COUNT(s)`. |
| **7. Total Distinct People** | `UNION` pattern combining `?person a uni:Student` and `?person a uni:Teacher`. | Cypher subquery `CALL { ... UNION ... }` evaluating distinct union of identifier properties. |

---

## Directory Structure

```text
Graph-and-Semantic-Database/
├── README.md                              # Technical architecture and query documentation
├── diagrams/
│   ├── er_diagram.png                     # Conceptual E-R diagram
│   ├── conceptual_er_model.drawio         # Draw.io editable E-R diagram
│   └── ontology_schema.drawio             # Draw.io editable ontology graph
├── semantic_web_rdf/
│   ├── ontology.ttl                       # W3C OWL/Turtle University Ontology
│   ├── ontology_definitions.txt           # Triples specification
│   ├── rdf_data_generator.py              # Automated CSV to RDF Triples ETL pipeline
│   ├── rdf_data_generator.ipynb           # Interactive ETL Jupyter notebook
│   ├── sparql_queries.rq                  # Standalone SPARQL query suite
│   ├── sparql_executor.py                 # CLI execution script for SPARQL queries
│   └── data/                              # Source tabular data & generated RDF triples
│       ├── Assigned_Hours.csv
│       ├── Course_Instances.csv
│       ├── Course_plannings.csv
│       ├── Courses.csv
│       ├── Programmes.csv
│       ├── Programme_Courses.csv
│       ├── Registrations.csv
│       ├── Reported_Hours.csv
│       ├── Senior_Teachers.csv
│       ├── Students.csv
│       ├── Teaching_Assistants.csv
│       ├── divisions.csv
│       └── university_data.ttl            # Serialized Turtle knowledge graph (~7.5 MB)
└── neo4j_graph/
    ├── cypher_queries.cql                 # Standalone Cypher query suite
    ├── neo4j_data_importer_config.zip     # Neo4j Data Importer mapping archive
    └── data/                              # Pre-processed CSVs for property graph import
        ├── Course_Instances.csv
        ├── Course_plannings.csv
        ├── Courses.csv
        ├── Programmes.csv
        ├── Programme_Courses.csv
        ├── Registrations.csv
        ├── Senior_Teachers.csv
        ├── Students.csv
        ├── Teaching_Assistants.csv
        ├── divisions.csv
        └── hours.csv
```

---

## Getting Started & Execution

### Prerequisites
- Python 3.9+
- `rdflib` (`pip install rdflib`)
- (Optional) Neo4j Desktop, Neo4j AuraDB, or GraphDB

### Running the Semantic Web Pipeline
```bash
cd semantic_web_rdf

# 1. Regenerate knowledge graph triples from source CSVs (optional):
python rdf_data_generator.py

# 2. Execute all SPARQL analytical queries:
python sparql_executor.py
```

### Running the Neo4j Pipeline
1. Open Neo4j Browser or connect to a Neo4j instance.
2. In the Neo4j Data Importer tool, upload `neo4j_data_importer_config.zip` alongside the CSV files in `neo4j_graph/data/`.
3. Open `neo4j_graph/cypher_queries.cql` and execute the queries against your active graph database.
