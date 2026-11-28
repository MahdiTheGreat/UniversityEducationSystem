# University Education Information System

[![MySQL](https://img.shields.io/badge/RDBMS-MySQL%208.0-blue.svg?logo=mysql&logoColor=white)](projects/Relational-SQL-Database)
[![RDF / OWL](https://img.shields.io/badge/Semantic%20Web-RDF%20%7C%20OWL%20%7C%20Turtle-purple.svg)](projects/Graph-and-Semantic-Database)
[![Neo4j](https://img.shields.io/badge/Graph%20Database-Neo4j%20Cypher-008CC1.svg?logo=neo4j&logoColor=white)](projects/Graph-and-Semantic-Database)
[![SPARQL](https://img.shields.io/badge/Query%20Language-SPARQL%201.1-darkgreen.svg)](projects/Graph-and-Semantic-Database)

A multi-paradigm database repository implementing a comprehensive **University Education Information System**. This repository models the core operations of higher education institutions—academic programmes, departmental hierarchies, course instances, student registrations, faculty workloads, and research facilities—across distinct data management paradigms:

1. **Relational Database Management System (RDBMS / MySQL)**
2. **Semantic Web & Knowledge Graph (RDF / OWL / SPARQL)**
3. **Labeled Property Graph (Neo4j / Cypher)**

---

## Projects Overview

The repository is partitioned into two specialized implementations located inside the [`projects/`](projects/) directory:

```
UniversityEducationSystem/
└── projects/
    ├── Relational-SQL-Database/       # MySQL RDBMS schema, DDL/DML scripts & triggers
    └── Graph-and-Semantic-Database/   # Semantic Web (RDF/SPARQL) & Graph DB (Neo4j/Cypher)
```

---

### 1. [Relational SQL Database](projects/Relational-SQL-Database)
*Technology Stack: MySQL 8.0, SQL DDL/DML, MySQL Workbench EER*

A classic relational enterprise implementation featuring:
- **14 Normalized Tables:** Comprehensive modeling of students, faculty, department chairs, educational deputies, laboratory instruments, and project supervision.
- **Auditing & Integrity Triggers:** Stored triggers capturing historical username changes (`UsernameTrigger`) and enforcing cascading referential constraints upon record removal.
- **Analytical Query Suites:** 26 row-based filter scripts and 15 advanced reporting queries with complex joins, aggregations, and subqueries.
- **Visual EER Model:** Complete entity-relationship diagram and native MySQL Workbench (`.mwb`) model file.

➡️ Read the full [Relational Database Documentation](projects/Relational-SQL-Database/README.md).

---

### 2. [Graph & Semantic Database](projects/Graph-and-Semantic-Database)
*Technology Stack: W3C RDF/OWL, Turtle, SPARQL 1.1, Python (RDFLib), Neo4j, Cypher*

An advanced multi-model graph study implementing the university data model across semantic web and property graph architectures:
- **Semantic Web & Knowledge Graph:**
  - Formal ontology design in Turtle (`ontology.ttl`) using namespace `http://www.semanticweb.org/university/`.
  - Relationship reification solving RDF predicate attribute limitations (`TeacherCourseHours`, `Enrollment`, `Registration`, `CourseOffering`).
  - Automated Python ETL pipeline (`rdf_data_generator.py`) converting tabular CSV records into ~45,000+ RDF triples (`university_data.ttl`).
  - SPARQL analytical query suite (`sparql_queries.rq` & `sparql_executor.py`).
- **Neo4j Property Graph:**
  - Labeled property graph model with attributed relationships (`[:TEACHES {assignedHours, reportedHours}]`).
  - Automated Neo4j Data Importer mapping configuration.
  - Cypher query collection (`cypher_queries.cql`) utilizing pattern matching and graph traversals.

➡️ Read the full [Graph & Semantic Database Documentation](projects/Graph-and-Semantic-Database/README.md).

---

## Paradigm Comparison

| Architecture Feature | Relational RDBMS (MySQL) | Semantic Web (RDF / OWL) | Property Graph (Neo4j) |
| :--- | :--- | :--- | :--- |
| **Data Model** | Tables (Tuples & Attributes) | Directed Labeled Triples (`Subject-Predicate-Object`) | Nodes, Labeled Edges & Key-Value Properties |
| **Primary Query Language** | SQL | SPARQL 1.1 | Cypher |
| **Relationship Storage** | Foreign Keys & Join Tables (`Takes`, `TeacherCourseHours`) | First-class Graph Predicates (URI-based) | Native Pointer-based Graph Traversals |
| **Edge Attributes** | Supported via associative bridge tables | Requires Relationship Reification (Intermediate Entities) | Supported natively on relationship edges |
| **Schema Strictness** | Rigid pre-defined schema with DDL constraints | Flexible graph schema defined via OWL/RDFS | Flexible property schema with optional label indexes |
| **Hierarchy / Subclassing** | Modeled via parent tables or role discriminator columns | Formal OWL inference (`SeniorTeacher subClassOf Teacher`) | Multiple node labels on single entities |

---

## License
Distributed under the MIT License. See [LICENSE](LICENSE) for details.
