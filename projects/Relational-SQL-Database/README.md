# University Education System — Relational SQL Database

[![MySQL](https://img.shields.io/badge/Database-MySQL-4479A1.svg?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![SQL DDL & DML](https://img.shields.io/badge/Language-SQL%20DDL%20%2F%20DML-blue.svg)](https://en.wikipedia.org/wiki/Data_definition_language)
[![Workbench EER](https://img.shields.io/badge/Modeling-MySQL%20Workbench%20EER-orange.svg)](https://www.mysql.com/products/workbench/)

A relational database system (RDBMS) implementing a **University Education Information System** in MySQL. The system models administrative departments, faculty hierarchies, laboratory management, student course registrations, research projects, timeslots, and automated auditing triggers.

---

## Table of Contents
- [System Architecture & EER Diagram](#system-architecture--eer-diagram)
- [Relational Schema Overview](#relational-schema-overview)
- [Database Tables & Relationships](#database-tables--relationships)
- [Queries, Views & Selection Scripts](#queries-views--selection-scripts)
- [Automated Database Triggers](#automated-database-triggers)
- [Directory Structure](#directory-structure)
- [Installation & Database Setup](#installation--database-setup)

---

## System Architecture & EER Diagram

The relational data model was authored using **MySQL Workbench EER** modeling, establishing explicit referential integrity, cascading foreign keys, check constraints, and indexing:

- **MySQL Workbench Model File:** [model.mwb](model.mwb)
- **High-Resolution ER Diagram PDF:** [ERDiagram_UniversityEducationSystem.pdf](ERDiagram_UniversityEducationSystem.pdf)

```mermaid
erDiagram
    Users ||--o{ UsernameChanges : "logs changes"
    Users ||--o{ Student : "extends"
    Users ||--o{ Teacher : "extends"
    Users ||--o{ EducationalExpert : "extends"
    Users ||--o{ EducationalDeputy : "extends"
    Users ||--o{ DepartmentHead : "extends"
    Users ||--o{ LabDirector : "extends"

    DepartmentHead ||--o{ Course : "approves"
    Teacher ||--o{ Course : "instructs"
    Teacher ||--o{ Project : "supervises"
    Student ||--o{ Takes : "registers"
    Course ||--o{ Takes : "enrolled in"
    Course ||--o{ Timeslot : "scheduled at"
    LabDirector ||--o{ Lab : "manages"
    Lab ||--o{ LabInstrument : "houses"
```

---

## Relational Schema Overview

The relational schema implements 14 normalized tables:
- **Core User Identity:** `Users`, `UsernameChanges` (audit trail)
- **Institutional Roles:** `Student`, `Teacher`, `DepartmentHead`, `EducationalDeputy`, `EducationalExpert`, `LabDirector`
- **Academic Administration:** `Course`, `Takes` (M:N enrollment bridge), `Timeslot`, `Project`
- **Laboratory Infrastructure:** `Lab`, `LabInstrument`

---

## Database Tables & Relationships

| Table Name | Description | Key Foreign Key References |
| :--- | :--- | :--- |
| `Users` | Master user registry with role classifications and credentials. | Primary Key: `user_id` |
| `UsernameChanges` | Audit log capturing historical username mutations with timestamps. | `user_id` $\rightarrow$ `Users(user_id)` |
| `Student` | Student demographic records, academic standing, and advisor mapping. | `student_id` $\rightarrow$ `Users(user_id)`, `adviser_id` $\rightarrow$ `Teacher(teacher_id)` |
| `Teacher` | Faculty member records, educational level, and department affiliation. | `teacher_id` $\rightarrow$ `Users(user_id)` |
| `DepartmentHead` | Department chairs overseeing faculty and course approvals. | `head_id` $\rightarrow$ `Teacher(teacher_id)` |
| `EducationalDeputy` | Academic vice-deans managing curricula and academic compliance. | `deputy_id` $\rightarrow$ `Users(user_id)` |
| `EducationalExpert` | Departmental administrative and curriculum specialists. | `expert_id` $\rightarrow$ `Users(user_id)` |
| `Course` | Academic courses catalog, credit weights, prerequisite chains, and instructors. | `instructor_id` $\rightarrow$ `Teacher(teacher_id)`, `head_id` $\rightarrow$ `DepartmentHead(head_id)` |
| `Takes` | Course enrollment records storing academic grades, semester terms, and evaluations. | `student_id` $\rightarrow$ `Student(student_id)`, `course_id` $\rightarrow$ `Course(course_id)` |
| `Timeslot` | Classroom schedule allocations mapping course lectures across weekday intervals. | `course_id` $\rightarrow$ `Course(course_id)` |
| `Project` | Capstone and research projects mapped to students and faculty supervisors. | `supervisor_id` $\rightarrow$ `Teacher(teacher_id)`, `student_id` $\rightarrow$ `Student(student_id)` |
| `Lab` | Departmental research and teaching laboratory facilities. | `director_id` $\rightarrow$ `LabDirector(director_id)` |
| `LabDirector` | Faculty or staff members appointed as laboratory administrators. | `director_id` $\rightarrow$ `Users(user_id)` |
| `LabInstrument` | Inventory of laboratory instruments, calibration statuses, and serial identifiers. | `lab_id` $\rightarrow$ `Lab(lab_id)` |

---

## Queries, Views & Selection Scripts

The repository organizes analytical operations into two modular script libraries:

### 1. Row-Based Selection Scripts (`RowBasedSelectionScripts/`)
A collection of 26 focused modular queries testing specific table filters, existence constraints, and predicate evaluations:
- `CourseCreditsBiggerThan.sql` / `CourseYearBiggerThan20...sql`
- `DepartmentHeadYearly_b...sql` / `EducationalDeputyDepartment...sql`
- `LabInstrumentStatusEqu...sql` / `LabLab_director_idInLa...sql`
- `StudentAdviser_idEqual...sql` / `TeacherEducationEquals...sql`
- Existence verification queries (`CourseExists.sql`, `TeacherExists.sql`, `LabNotExists.sql`)

### 2. Analytical Queries & Reporting (`SelectionScriptsPartII/`)
A suite of 15 advanced SQL queries (`SelectionQuery1.sql` through `SelectionQuery15.sql` and [allQueries.sql](SelectionScriptsPartII/allQueries.sql)):
- Multi-table `JOIN` operations correlating faculty teaching loads with student enrollment counts.
- Aggregation with `GROUP BY`, `HAVING`, and nested subqueries.
- GPA calculations, prerequisite validation, and course capacity utilization metrics.

---

## Automated Database Triggers

The database enforces business rules and security audits via stored triggers:

1. **Audit Logging Trigger (`UsernameTrigger.sql`):**
   - Automatically intercepts `AFTER UPDATE` events on the `Users` table.
   - If `OLD.username != NEW.username`, inserts an entry into `UsernameChanges` containing the `user_id`, previous username, updated username, and the execution timestamp `NOW()`.

2. **Cascading Integrity & Delete Triggers (`DeleteTrigger1.sql`, `DeleteTrigger2.sql`):**
   - Protects referential integrity when course offerings or user accounts are decommissioned.
   - Safely cleans dependent records in child tables or archives historical records prior to entity deletion.

---

## Directory Structure

```text
Relational-SQL-Database/
├── README.md                              # Relational database documentation
├── ERDiagram_UniversityEducationSystem.pdf # Comprehensive EER diagram
├── model.mwb                              # Editable MySQL Workbench EER model
├── CreateTables&InsertData/               # DDL scripts and source dataset CSVs
│   ├── Course.sql
│   ├── DepartmentHead.sql
│   ├── EducationalDeputy.sql
│   ├── EducationalExpert.sql
│   ├── Lab.sql
│   ├── LabDirector.sql
│   ├── LabInstrument.sql
│   ├── Project.sql
│   ├── Student.sql
│   ├── Takes.sql
│   ├── Teacher.sql
│   ├── Timeslot.sql
│   ├── UsernameChanges.sql
│   ├── Users.sql
│   └── Data-*.csv                         # Populated tabular records
├── RowBasedSelectionScripts/              # Modular selection queries
│   ├── Course.sql
│   ├── CourseCreditsBiggerThan.sql
│   ├── ScriptDescription.pdf
│   └── ... (26 SQL queries)
└── SelectionScriptsPartII/                # Advanced reporting and triggers
    ├── allQueries.sql                     # Combined analytical queries
    ├── DeleteTrigger1.sql                 # Integrity trigger
    ├── DeleteTrigger2.sql                 # Integrity trigger
    ├── UsernameTrigger.sql               # Audit trail trigger
    ├── SelectionQuery1.sql - 15.sql       # Complex analytical queries
    └── ScriptDescription.pdf
```

---

## Installation & Database Setup

### Prerequisites
- MySQL Server 8.0+
- (Optional) MySQL Workbench

### Initializing the Database
```bash
# 1. Connect to MySQL client:
mysql -u root -p

# 2. Create the database:
CREATE DATABASE university_education_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE university_education_system;

# 3. Execute table creation scripts:
source CreateTables&InsertData/Users.sql;
source CreateTables&InsertData/Teacher.sql;
source CreateTables&InsertData/Student.sql;
source CreateTables&InsertData/DepartmentHead.sql;
source CreateTables&InsertData/Course.sql;
source CreateTables&InsertData/Takes.sql;
source CreateTables&InsertData/Timeslot.sql;
source CreateTables&InsertData/Project.sql;
source CreateTables&InsertData/LabDirector.sql;
source CreateTables&InsertData/Lab.sql;
source CreateTables&InsertData/LabInstrument.sql;
source CreateTables&InsertData/EducationalDeputy.sql;
source CreateTables&InsertData/EducationalExpert.sql;
source CreateTables&InsertData/UsernameChanges.sql;

# 4. Deploy stored triggers:
source SelectionScriptsPartII/UsernameTrigger.sql;
source SelectionScriptsPartII/DeleteTrigger1.sql;
source SelectionScriptsPartII/DeleteTrigger2.sql;
```
