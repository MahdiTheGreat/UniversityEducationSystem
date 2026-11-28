// ==============================================================================
// University Education Property Graph — Neo4j Cypher Analytical Query Suite
// ==============================================================================

// ------------------------------------------------------------------------------
// Query 1: Find the name, director, and department of all academic programmes
// ------------------------------------------------------------------------------
MATCH (director:SeniorTeacher)-[:DIRECTS]->(programme:Programme)-[:DESIGNED_BY]->(dept:Department)
RETURN programme.programmeName AS Programme,
       director.teacherName AS Director,
       dept.departmentName AS Department
ORDER BY Programme;

// ------------------------------------------------------------------------------
// Query 2: Find the names of all students who worked as teaching assistants
//          in courses given by the D3-2 division in study period 2 of 2023/2024
// ------------------------------------------------------------------------------
MATCH (ta:TeachingAssistant)-[:TEACHES]->(ci:CourseInstance)-[:PLANNED_FOR]->(c:Course)-[:OVERSEEN_BY]->(d:Division)
WHERE d.divisionName = "D3-2"
  AND ci.studyPeriod = 2
  AND ci.academicYear = "2023-2024"
RETURN DISTINCT ta.teacherName AS TeachingAssistant,
       c.courseCode AS CourseCode;

// ------------------------------------------------------------------------------
// Query 3: Find all teachers who are assigned more than 120 hours in course 1015
//          in study period 1 of academic year 2018/2019
// ------------------------------------------------------------------------------
MATCH (teacher:SeniorTeacher)-[t:TEACHES]->(ci:CourseInstance)-[:PLANNED_FOR]->(c:Course)
WHERE t.assignedHours > 120
  AND c.courseCode = 1015
  AND ci.academicYear = "2018-2019"
  AND ci.studyPeriod = 1
RETURN teacher.teacherId AS TeacherID, "SeniorTeacher" AS Role
UNION
MATCH (ta:TeachingAssistant)-[t:TEACHES]->(ci:CourseInstance)-[:PLANNED_FOR]->(c:Course)
WHERE t.assignedHours > 120
  AND c.courseCode = 1015
  AND ci.academicYear = "2018-2019"
  AND ci.studyPeriod = 1
RETURN ta.teacherId AS TeacherID, "TeachingAssistant" AS Role;

// ------------------------------------------------------------------------------
// Query 4: Find all students registered for course instance I-910 that were
//          NOT registered for course instance I-911
// ------------------------------------------------------------------------------
MATCH (s:Student)-[:REGISTERED_TO]->(ci1:CourseInstance {instanceId: "I-910"})
WHERE NOT EXISTS {
    MATCH (s)-[:REGISTERED_TO]->(ci2:CourseInstance {instanceId: "I-911"})
}
RETURN s.studentId AS StudentID;

// ------------------------------------------------------------------------------
// Query 5: Find all programmes along with the total number of owned courses,
//          ordered in descending count
// ------------------------------------------------------------------------------
MATCH (c:Course)
RETURN c.ownedBy AS Programme,
       COUNT(c) AS NumberOfOwnedCourses
ORDER BY NumberOfOwnedCourses DESC;

// ------------------------------------------------------------------------------
// Query 6: Find the total number of senior teachers
// ------------------------------------------------------------------------------
MATCH (s:SeniorTeacher)
RETURN COUNT(s) AS SeniorTeacherCount;

// ------------------------------------------------------------------------------
// Query 7: Count the total number of distinct people (Students, Senior Teachers, TAs)
// ------------------------------------------------------------------------------
CALL {
    MATCH (s:Student)
    RETURN s.studentId AS personId
    UNION
    MATCH (t:SeniorTeacher)
    RETURN t.teacherId AS personId
    UNION
    MATCH (ta:TeachingAssistant)
    RETURN ta.teacherId AS personId
}
RETURN COUNT(DISTINCT personId) AS TotalPeopleCount;
