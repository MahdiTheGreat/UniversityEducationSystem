"""
University Knowledge Graph — SPARQL Query Runner
Executes analytical SPARQL queries against the generated RDF Turtle graph.
"""

import os
from rdflib import Graph

QUERIES = [
    (
        "1. Academic Programmes, Directors & Departments",
        """
        PREFIX uni: <http://www.semanticweb.org/university/>
        SELECT ?programmeName ?directorName ?departmentName
        WHERE {
            ?programme a uni:Programme ;
                       uni:hasProgrammeName ?programmeName ;
                       uni:designedBy ?department .
            ?director  uni:directs ?programme ;
                       uni:hasTeacherName ?directorName .
            ?department uni:hasDepartmentName ?departmentName .
        }
        ORDER BY ?programmeName
        """
    ),
    (
        "2. Teaching Assistants in Division D3-2 (SP2, 2023-2024)",
        """
        PREFIX uni: <http://www.semanticweb.org/university/>
        SELECT DISTINCT ?taName ?courseCode
        WHERE {
            ?teacher a uni:Teacher ;
                     uni:hasTeacherName ?taName ;
                     uni:hasHours ?hours .
            ?hours   uni:allocatedTo ?courseInstance .
            ?courseInstance uni:hasStudyPeriod 2 ;
                            uni:courseInstanceHasAcademicYear "2023-2024" ;
                            uni:plannedFor ?course .
            ?course  uni:hasCourseCode ?courseCode ;
                     uni:overseenBy ?division .
            ?division uni:hasDivisionName "D3-2" .
            FILTER NOT EXISTS {
                ?teacher a uni:SeniorTeacher .
            }
        }
        ORDER BY ?taName
        """
    ),
    (
        "3. Teachers Assigned >120 Hours in Course 1015 (SP1, 2018-2019)",
        """
        PREFIX uni: <http://www.semanticweb.org/university/>
        SELECT DISTINCT ?teacher
        WHERE {
            ?teacher a uni:Teacher ;
                     uni:hasHours ?hours .
            ?hours   uni:hasAssignedHours ?assignedHours ;
                     uni:allocatedTo ?courseInstance .
            ?courseInstance uni:courseInstanceHasAcademicYear "2018-2019" ;
                            uni:hasStudyPeriod 1 ;
                            uni:plannedFor ?course .
            ?course  uni:hasCourseCode "1015" .
            FILTER(?assignedHours > 120)
        }
        """
    ),
    (
        "4. Students Registered for I-910 but NOT I-911",
        """
        PREFIX uni: <http://www.semanticweb.org/university/>
        SELECT DISTINCT ?student
        WHERE {
            ?reg1 a uni:Registration ;
                  uni:appliesTo uni:I-910 ;
                  uni:madeFor ?student .
            FILTER NOT EXISTS {
                ?reg2 a uni:Registration ;
                      uni:appliesTo uni:I-911 ;
                      uni:madeFor ?student .
            }
        }
        """
    ),
    (
        "5. Number of Owned Courses per Programme",
        """
        PREFIX uni: <http://www.semanticweb.org/university/>
        SELECT ?programme (COUNT(?course) AS ?numberOfCourses)
        WHERE {
            ?course a uni:Course ;
                    uni:isOwnedBy ?programme .
        }
        GROUP BY ?programme
        ORDER BY DESC(?numberOfCourses)
        """
    ),
    (
        "6. Senior Teacher Count",
        """
        PREFIX uni: <http://www.semanticweb.org/university/>
        SELECT (COUNT(DISTINCT ?seniorTeacher) AS ?seniorTeacherCount)
        WHERE {
            ?seniorTeacher a uni:SeniorTeacher .
        }
        """
    ),
    (
        "7. Total Population Count (Students + Teachers)",
        """
        PREFIX uni: <http://www.semanticweb.org/university/>
        SELECT (COUNT(DISTINCT ?person) AS ?totalPeopleCount)
        WHERE {
            { ?person a uni:Student . }
            UNION
            { ?person a uni:Teacher . }
        }
        """
    )
]

def run_queries(ttl_path: str):
    print(f"Loading RDF graph from: {ttl_path} ...")
    g = Graph()
    g.parse(ttl_path, format="turtle")
    print(f"Loaded {len(g)} triples successfully.\n")

    for title, query in QUERIES:
        print("=" * 70)
        print(f"Executing Query: {title}")
        print("=" * 70)
        results = g.query(query)
        for row in results:
            print(" | ".join(str(val) for val in row))
        print(f"Row count: {len(results)}\n")

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    ttl_file = os.path.join(script_dir, "data", "university_data.ttl")
    if os.path.exists(ttl_file):
        run_queries(ttl_file)
    else:
        print(f"RDF file not found at {ttl_file}. Please run rdf_data_generator.py first.")
