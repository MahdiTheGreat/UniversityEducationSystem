"""
University Education Knowledge Graph — RDF Data Generator
Transforms normalized CSV tables into RDF triples adhering to the University OWL Ontology.
"""

import os
import csv
from rdflib import Graph, URIRef, Literal, Namespace, RDF, RDFS, XSD, OWL

def build_knowledge_graph(data_dir: str, output_file: str):
    print(f"Initializing RDF graph from data in: {data_dir}")
    g = Graph()

    # Define namespaces
    UNI = Namespace("http://www.semanticweb.org/university/")
    g.bind("uni", UNI)

    ontology_uri = URIRef("http://www.semanticweb.org/university/")
    g.add((ontology_uri, RDF.type, OWL.Ontology))
    g.add((UNI.SeniorTeacher, RDFS.subClassOf, UNI.Teacher))

    def create_uri(base, identifier):
        clean_id = str(identifier).strip().replace(" ", "_").replace(",", "")
        return URIRef(f"{base}{clean_id}")

    # 1. Process Courses.csv
    courses_csv = os.path.join(data_dir, "Courses.csv")
    if os.path.exists(courses_csv):
        print(f"Processing {courses_csv}...")
        with open(courses_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                course_uri = create_uri(UNI, row["Course code"])
                g.add((course_uri, RDF.type, UNI.Course))
                g.add((course_uri, UNI.hasCourseName, Literal(row["Course name"], datatype=XSD.string)))
                g.add((course_uri, UNI.hasCourseCode, Literal(row["Course code"], datatype=XSD.string)))
                g.add((course_uri, UNI.hasCredits, Literal(float(row["Credits"]), datatype=XSD.float)))
                g.add((course_uri, UNI.hasLevel, Literal(row["Level"], datatype=XSD.string)))

                dept_uri = create_uri(UNI, row["Department"])
                g.add((dept_uri, RDF.type, UNI.Department))
                g.add((course_uri, UNI.isOwnedBy, create_uri(UNI, row["Owned By"])))
                g.add((course_uri, UNI.overseenBy, create_uri(UNI, row["Division"])))

    # 2. Process Programmes.csv
    programmes_csv = os.path.join(data_dir, "Programmes.csv")
    if os.path.exists(programmes_csv):
        print(f"Processing {programmes_csv}...")
        with open(programmes_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                prog_uri = create_uri(UNI, row["Programme code"])
                g.add((prog_uri, RDF.type, UNI.Programme))
                g.add((prog_uri, UNI.hasProgrammeName, Literal(row["Programme name"], datatype=XSD.string)))
                g.add((prog_uri, UNI.hasProgrammeCode, Literal(row["Programme code"], datatype=XSD.string)))

                dept_uri = create_uri(UNI, row["Department name"])
                g.add((prog_uri, UNI.designedBy, dept_uri))

                teacher_uri = create_uri(UNI, row["Director"])
                g.add((teacher_uri, RDF.type, UNI.SeniorTeacher))
                g.add((teacher_uri, UNI.directs, prog_uri))

    # 3. Process Course_Instances.csv
    instances_csv = os.path.join(data_dir, "Course_Instances.csv")
    if os.path.exists(instances_csv):
        print(f"Processing {instances_csv}...")
        with open(instances_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                instance_uri = create_uri(UNI, row["Instance_id"])
                g.add((instance_uri, RDF.type, UNI.CourseInstance))
                g.add((instance_uri, UNI.hasStudyPeriod, Literal(int(float(row["Study period"])), datatype=XSD.int)))
                g.add((instance_uri, UNI.courseInstanceHasAcademicYear, Literal(row["Academic year"], datatype=XSD.string)))

                course_uri = create_uri(UNI, row["Course code"])
                g.add((instance_uri, UNI.plannedFor, course_uri))

                examiner_uri = create_uri(UNI, row["Examiner"])
                g.add((examiner_uri, RDF.type, UNI.SeniorTeacher))
                g.add((examiner_uri, UNI.isExaminerOf, instance_uri))

    # 4. Process Course_plannings.csv
    plannings_csv = os.path.join(data_dir, "Course_plannings.csv")
    if os.path.exists(plannings_csv):
        print(f"Processing {plannings_csv}...")
        with open(plannings_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                instance_uri = create_uri(UNI, f"{row['Course']}_instance")
                g.add((instance_uri, UNI.hasNumStudent, Literal(int(row["Planned number of Students"]), datatype=XSD.int)))
                g.add((instance_uri, UNI.hasSeniorHours, Literal(int(row["Senior Hours"]), datatype=XSD.int)))
                g.add((instance_uri, UNI.hasAssistantHours, Literal(int(row["Assistant Hours"]), datatype=XSD.int)))

    # 5. Process Programme_Courses.csv
    prog_courses_csv = os.path.join(data_dir, "Programme_Courses.csv")
    if os.path.exists(prog_courses_csv):
        print(f"Processing {prog_courses_csv}...")
        with open(prog_courses_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                offering_uri = create_uri(UNI, f"{row['Programme code']}_{row['Course']}_{row['Academic Year']}")
                g.add((offering_uri, RDF.type, UNI.CourseOffering))
                g.add((offering_uri, UNI.appliesToProgramme, create_uri(UNI, row["Programme code"])))
                g.add((offering_uri, UNI.includesCourse, create_uri(UNI, row["Course"])))

    # 6. Process Registrations.csv
    reg_csv = os.path.join(data_dir, "Registrations.csv")
    if os.path.exists(reg_csv):
        print(f"Processing {reg_csv}...")
        with open(reg_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                registration_uri = create_uri(UNI, f"{row['Student id']}_{row['Course Instance']}")
                g.add((registration_uri, RDF.type, UNI.Registration))
                g.add((registration_uri, UNI.hasStatus, Literal(row["Status"], datatype=XSD.string)))
                if row.get("Grade"):
                    try:
                        g.add((registration_uri, UNI.hasGrade, Literal(int(float(row["Grade"])), datatype=XSD.int)))
                    except ValueError:
                        pass
                g.add((registration_uri, UNI.appliesTo, create_uri(UNI, row["Course Instance"])))
                g.add((registration_uri, UNI.madeFor, create_uri(UNI, row["Student id"])))

    # 7. Process Senior_Teachers.csv
    st_csv = os.path.join(data_dir, "Senior_Teachers.csv")
    if os.path.exists(st_csv):
        print(f"Processing {st_csv}...")
        with open(st_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                teacher_uri = create_uri(UNI, row["Teacher id"])
                g.add((teacher_uri, RDF.type, UNI.SeniorTeacher))
                g.add((teacher_uri, RDF.type, UNI.Teacher))
                g.add((teacher_uri, UNI.hasTeacherName, Literal(row["Teacher name"], datatype=XSD.string)))
                g.add((teacher_uri, UNI.hasTeacherID, Literal(row["Teacher id"], datatype=XSD.string)))

                dept_uri = create_uri(UNI, row["Department name"])
                div_uri = create_uri(UNI, row["Division name"])
                g.add((teacher_uri, UNI.worksIn, div_uri))
                g.add((dept_uri, RDF.type, UNI.Department))
                g.add((dept_uri, UNI.hasDepartmentName, Literal(row["Department name"], datatype=XSD.string)))
                g.add((div_uri, RDF.type, UNI.Division))
                g.add((div_uri, UNI.hasDivisionName, Literal(row["Division name"], datatype=XSD.string)))
                g.add((div_uri, UNI.belongsTo, dept_uri))

    # 8. Process Teaching_Assistants.csv
    ta_csv = os.path.join(data_dir, "Teaching_Assistants.csv")
    if os.path.exists(ta_csv):
        print(f"Processing {ta_csv}...")
        with open(ta_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                teacher_uri = create_uri(UNI, row["Teacher id"])
                g.add((teacher_uri, RDF.type, UNI.Teacher))
                g.add((teacher_uri, UNI.hasTeacherName, Literal(row["Teacher name"], datatype=XSD.string)))
                g.add((teacher_uri, UNI.hasTeacherID, Literal(row["Teacher id"], datatype=XSD.string)))

                dept_uri = create_uri(UNI, row["Department name"])
                div_uri = create_uri(UNI, row["Division name"])
                g.add((teacher_uri, UNI.worksIn, div_uri))
                g.add((dept_uri, RDF.type, UNI.Department))
                g.add((dept_uri, UNI.hasDepartmentName, Literal(row["Department name"], datatype=XSD.string)))
                g.add((div_uri, RDF.type, UNI.Division))
                g.add((div_uri, UNI.hasDivisionName, Literal(row["Division name"], datatype=XSD.string)))
                g.add((div_uri, UNI.belongsTo, dept_uri))

    # 9. Process Assigned_Hours.csv
    assigned_csv = os.path.join(data_dir, "Assigned_Hours.csv")
    if os.path.exists(assigned_csv):
        print(f"Processing {assigned_csv}...")
        with open(assigned_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                hours_uri = create_uri(UNI, f"{row['Teacher Id']}_{row['Course code']}_{row['Academic Year']}")
                g.add((hours_uri, RDF.type, UNI.TeacherCourseHours))
                g.add((hours_uri, UNI.hasAssignedHours, Literal(int(float(row["Hours"])), datatype=XSD.int)))
                g.add((hours_uri, UNI.allocatedTo, create_uri(UNI, row["Course Instance"])))
                g.add((create_uri(UNI, row["Teacher Id"]), UNI.hasHours, hours_uri))

    # 10. Process Reported_Hours.csv
    reported_csv = os.path.join(data_dir, "Reported_Hours.csv")
    if os.path.exists(reported_csv):
        print(f"Processing {reported_csv}...")
        with open(reported_csv, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                hours_uri = create_uri(UNI, f"{row['Teacher Id']}_{row['Course code']}_hours")
                g.add((hours_uri, UNI.hasReportedHours, Literal(int(float(row["Hours"])), datatype=XSD.int)))

    print(f"Serializing {len(g)} triples to {output_file}...")
    g.serialize(destination=output_file, format="turtle")
    print(f"Successfully generated {output_file} ({os.path.getsize(output_file)} bytes)")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(script_dir, "data")
    output_path = os.path.join(data_dir, "university_data.ttl")
    build_knowledge_graph(data_dir, output_path)
