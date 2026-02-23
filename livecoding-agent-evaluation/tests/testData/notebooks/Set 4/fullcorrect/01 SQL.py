# Databricks notebook source
# MAGIC %md
# MAGIC # Databricks Coding Challenge - SQL

# COMMAND ----------

# MAGIC %md
# MAGIC
# MAGIC Go through the following table structures and use them to solve the SQL problems.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **teachers table**
# MAGIC
# MAGIC | Column           | Description                                                      |
# MAGIC |------------------|------------------------------------------------------------------|
# MAGIC | teacher_id       | Auto-incremented unique identifier for each teacher.            |
# MAGIC | name             | Name of the teacher.                                            |
# MAGIC | subject_id       | Unique identifier for each subject.                             |
# MAGIC | subject_name     | Name of the subject.                                            |
# MAGIC | subject_teacher  | Name of the teacher assigned to the subject.                    |
# MAGIC | subject_status   | Status of the subject (e.g., 'Active', 'Inactive').             |
# MAGIC | subject_date     | Date when the subject was added or last modified.               |
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **students table**
# MAGIC
# MAGIC | Column     | Description                                                                 |
# MAGIC |------------|-----------------------------------------------------------------------------|
# MAGIC | student_id | Auto-incremented unique identifier for each student.                        |
# MAGIC | name       | Name of the student.                                                        |
# MAGIC | teacher_id | Foreign key referencing `teachers.teacher_id`.                              |
# MAGIC | mark       | Mark obtained by the student in the subject taught by the assigned teacher. |
# MAGIC

# COMMAND ----------

# DBTITLE 1,Code Setup - Execute below
# MAGIC %sql
# MAGIC CREATE OR REPLACE TEMPORARY VIEW teachers_raw AS
# MAGIC SELECT 'Mr. Smith' AS name,
# MAGIC        101        AS subject_id,
# MAGIC        'Math'     AS subject_name,
# MAGIC        'Mr. Smith' AS subject_teacher,
# MAGIC        'Active'   AS subject_status,
# MAGIC        DATE('2023-09-01') AS subject_date
# MAGIC UNION ALL
# MAGIC SELECT  'Ms. Johnson', 102, 'Science', 'Ms. Johnson', 'Active', DATE('2023-09-02')
# MAGIC UNION ALL
# MAGIC SELECT  'Dr. Brown', 103, 'History', 'Dr. Brown', 'Inactive', DATE('2023-09-03')
# MAGIC UNION ALL
# MAGIC SELECT  'Mrs. Davis', 104, 'English', 'Mrs. Davis', 'Active', DATE('2023-09-04')
# MAGIC UNION ALL
# MAGIC SELECT  'Mr. Wilson', 105, 'Physics', 'Mr. Wilson', 'Active', DATE('2023-09-05')
# MAGIC UNION ALL
# MAGIC SELECT  'Ms. Lee', 106, 'Chemistry', 'Ms. Lee', 'Active', DATE('2023-09-06')
# MAGIC UNION ALL
# MAGIC SELECT  'Dr. Chen', 107, 'Biology', 'Dr. Chen', 'Active', DATE('2023-09-07')
# MAGIC UNION ALL
# MAGIC SELECT  'Mr. Kim', 108, 'Geography', 'Mr. Kim', 'Active', DATE('2023-09-08')
# MAGIC UNION ALL
# MAGIC SELECT  'Ms. Wang', 109, 'Economics', 'Ms. Wang', 'Active', DATE('2023-09-09')
# MAGIC UNION ALL
# MAGIC SELECT  'Dr. Patel', 110, 'Sociology', 'Dr. Patel', 'Active', DATE('2023-09-10')
# MAGIC UNION ALL
# MAGIC SELECT  'Mr. Singh', 111, 'Psychology', 'Mr. Singh', 'Active', DATE('2023-09-11')
# MAGIC UNION ALL
# MAGIC SELECT  'Ms. Gupta', 112, 'Political Science', 'Ms. Gupta', 'Active', DATE('2023-09-12')
# MAGIC UNION ALL
# MAGIC SELECT  'Dr. Sharma', 113, 'Law', 'Dr. Sharma', 'Active', DATE('2023-09-13')
# MAGIC UNION ALL
# MAGIC SELECT  'Mr. Kumar', 114, 'Art', 'Mr. Kumar', 'Active', DATE('2023-09-14')
# MAGIC UNION ALL
# MAGIC SELECT  'Ms. Verma', 115, 'Music', 'Ms. Verma', 'Active', DATE('2023-09-15');
# MAGIC CREATE OR REPLACE TEMPORARY VIEW teachers AS
# MAGIC SELECT
# MAGIC   ROW_NUMBER() OVER (ORDER BY name) AS teacher_id,
# MAGIC   name,
# MAGIC   subject_id,
# MAGIC   subject_name,
# MAGIC   subject_teacher,
# MAGIC   subject_status,
# MAGIC   subject_date
# MAGIC FROM teachers_raw;

# COMMAND ----------

# DBTITLE 1,Code Setup - Execute below
# MAGIC %sql
# MAGIC CREATE OR REPLACE TEMPORARY VIEW students_raw AS
# MAGIC SELECT 'Alice'   AS name, 1  AS teacher_id, 85 AS mark UNION ALL
# MAGIC SELECT 'Bob',         2, 90 UNION ALL
# MAGIC SELECT 'Charlie',     1, 78 UNION ALL
# MAGIC SELECT 'Diana',       3, 88 UNION ALL
# MAGIC SELECT 'Eve',         2, 92 UNION ALL
# MAGIC SELECT 'Frank',       4, 80 UNION ALL
# MAGIC SELECT 'Grace',       5, 85 UNION ALL
# MAGIC SELECT 'Hank',        6, 90 UNION ALL
# MAGIC SELECT 'Ivy',         7, 88 UNION ALL
# MAGIC SELECT 'Jack',        8, 92 UNION ALL
# MAGIC SELECT 'Kara',        9, 80 UNION ALL
# MAGIC SELECT 'Liam',       10, 85 UNION ALL
# MAGIC SELECT 'Mia',        11, 90 UNION ALL
# MAGIC SELECT 'Noah',       12, 88 UNION ALL
# MAGIC SELECT 'Olivia',     13, 92;
# MAGIC CREATE OR REPLACE TEMPORARY VIEW students AS
# MAGIC SELECT
# MAGIC   ROW_NUMBER() OVER (ORDER BY name) AS student_id,
# MAGIC   name,
# MAGIC   teacher_id,
# MAGIC   mark
# MAGIC FROM students_raw;

# COMMAND ----------

# MAGIC %md
# MAGIC # Question - 1(20 points)
# MAGIC  Write a query showing each teacher along with their corresponding students (if any). If a teacher has no students, the student_id, student_name, and mark columns will be NULL
# MAGIC Sample Output
# MAGIC
# MAGIC  teacher_id | teacher_name | subject_id | subject_name     | subject_teacher | subject_status | subject_date | student_id | student_name | mark |
# MAGIC -------------|--------------|------------|------------------|-----------------|----------------|--------------|------------|--------------|------|
# MAGIC  1           | Dr. Brown    | 103        | History          | Dr. Brown       | Inactive       | 2023-09-03   | 3          | Charlie      | 78   |
# MAGIC  1           | Dr. Brown    | 103        | History          | Dr. Brown       | Inactive       | 2023-09-03   | 1          | Alice        | 85   |
# MAGIC  2           | Dr. Chen     | 107        | Biology          | Dr. Chen        | Active         | 2023-09-07   | 5          | Eve          | 92   |
# MAGIC  2           | Dr. Chen     | 107        | Biology          | Dr. Chen        | Active         | 2023-09-07   | 2          | Bob          | 90   |
# MAGIC  3           | Dr. Patel    | 110        | Sociology        | Dr. Patel       | Active         | 2023-09-10   | 4          | Diana        | 88   |
# MAGIC  4           | Dr. Sharma   | 113        | Law              | Dr. Sharma      | Active         | 2023-09-13   | 6          | Frank        | 80   |
# MAGIC  5           | Mr. Kim      | 108        | Geography        | Mr. Kim         | Active         | 2023-09-08   | 7          | Grace        | 85   |
# MAGIC  6           | Mr. Kumar    | 114        | Art              | Mr. Kumar       | Active         | 2023-09-14   | 8          | Hank         | 90   |
# MAGIC  7           | Mr. Singh    | 111        | Psychology       | Mr. Singh       | Active         | 2023-09-11   | 9          | Ivy          | 88   |
# MAGIC  8           | Mr. Smith    | 101        | Math             | Mr. Smith       | Active         | 2023-09-01   | 10         | Jack         | 92   |
# MAGIC  9           | Mr. Wilson   | 105        | Physics          | Mr. Wilson      | Active         | 2023-09-05   | 11         | Kara         | 80   |
# MAGIC  10          | Mrs. Davis   | 104        | English          | Mrs. Davis      | Active         | 2023-09-04   | 12         | Liam         | 85   |
# MAGIC  11          | Ms. Gupta    | 112        | Political Science| Ms. Gupta       | Active         | 2023-09-12   | 13         | Mia          | 90   |
# MAGIC  12          | Ms. Johnson  | 102        | Science          | Ms. Johnson     | Active         | 2023-09-02   | 14         | Noah         | 88   |
# MAGIC  13          | Ms. Lee      | 106        | Chemistry        | Ms. Lee         | Active         | 2023-09-06   | 15         | Olivia       | 92   |
# MAGIC  14          | Ms. Verma    | 115        | Music            | Ms. Verma       | Active         | 2023-09-15   | NULL       | NULL         | NULL |
# MAGIC  15          | Ms. Wang     | 109        | Economics        | Ms. Wang        | Active         | 2023-09-09   | NULL       | NULL         | NULL |

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Query to perform a LEFT JOIN between teachers and students tables
# MAGIC SELECT 
# MAGIC     t.teacher_id,
# MAGIC     t.name AS teacher_name,
# MAGIC     t.subject_id,
# MAGIC     t.subject_name,
# MAGIC     t.subject_teacher,
# MAGIC     t.subject_status,
# MAGIC     t.subject_date,
# MAGIC     s.student_id,
# MAGIC     s.name AS student_name,
# MAGIC     s.mark
# MAGIC FROM 
# MAGIC     teachers t
# MAGIC LEFT JOIN 
# MAGIC     students s ON t.teacher_id = s.teacher_id;

# COMMAND ----------

# MAGIC %md
# MAGIC # Question - 2(40 points)
# MAGIC Write a query to produce the below output, showing the total number of students, average mark, maximum mark, and minimum mark for each teacher and subject combination. If a teacher has no students, the total_students, avg_mark, max_mark, and min_mark columns will be NULL. Choose the right Order By column
# MAGIC
# MAGIC Expected Output:
# MAGIC
# MAGIC  teacher_id | teacher_name | subject_name     | total_students | avg_mark | max_mark | min_mark |
# MAGIC ------------|--------------|------------------|----------------|----------|----------|----------|
# MAGIC  1          | Dr. Brown    | History          | 2              | 81.50    | 85       | 78       |
# MAGIC  2          | Dr. Chen     | Biology          | 2              | 91.00    | 92       | 90       |
# MAGIC  3          | Dr. Patel    | Sociology        | 1              | 88.00    | 88       | 88       |
# MAGIC  4          | Dr. Sharma   | Law              | 1              | 80.00    | 80       | 80       |
# MAGIC  5          | Mr. Kim      | Geography        | 1              | 85.00    | 85       | 85       |
# MAGIC  6          | Mr. Kumar    | Art              | 1              | 90.00    | 90       | 90       |
# MAGIC  7          | Mr. Singh    | Psychology       | 1              | 88.00    | 88       | 88       |
# MAGIC  8          | Mr. Smith    | Math             | 1              | 92.00    | 92       | 92       |
# MAGIC  9          | Mr. Wilson   | Physics          | 1              | 80.00    | 80       | 80       |
# MAGIC  10         | Mrs. Davis   | English          | 1              | 85.00    | 85       | 85       |
# MAGIC  11         | Ms. Gupta    | Political Science| 1              | 90.00    | 90       | 90       |
# MAGIC  12         | Ms. Johnson  | Science          | 1              | 88.00    | 88       | 88       |
# MAGIC  13         | Ms. Lee      | Chemistry        | 1              | 92.00    | 92       | 92       |
# MAGIC  14         | Ms. Verma    | Music            | 0              | NULL     | NULL     | NULL     |
# MAGIC  15         | Ms. Wang     | Economics        | 0              | NULL     | NULL     | NULL     |

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT 
# MAGIC     t.teacher_id,
# MAGIC     t.name AS teacher_name,
# MAGIC     t.subject_name,
# MAGIC     COUNT(s.student_id) AS total_students,
# MAGIC     AVG(s.mark) AS avg_mark,
# MAGIC     MAX(s.mark) AS max_mark,
# MAGIC     MIN(s.mark) AS min_mark
# MAGIC FROM 
# MAGIC     teachers t
# MAGIC LEFT JOIN 
# MAGIC     students s ON t.teacher_id = s.teacher_id
# MAGIC GROUP BY 
# MAGIC     t.teacher_id, t.name, t.subject_name
# MAGIC ORDER BY 
# MAGIC     total_students DESC,t.teacher_id ASC;

# COMMAND ----------

# MAGIC %md
# MAGIC # Question - 3(40 points)
# MAGIC Write a query that calculates the average mark for each teacher and then ranks the teachers based on these average marks.
# MAGIC Expected Output:
# MAGIC
# MAGIC  teacher_id | teacher_name | avg_mark | rank |
# MAGIC ------------|--------------|----------|------|
# MAGIC  8          | Mr. Smith    | 92       | 1    |
# MAGIC  13         | Ms. Lee      | 92       | 1    |
# MAGIC  2          | Dr. Chen     | 91       | 2    |
# MAGIC  6          | Mr. Kumar    | 90       | 3    |
# MAGIC  11         | Ms. Gupta    | 90       | 3    |
# MAGIC  3          | Dr. Patel    | 88       | 4    |
# MAGIC  7          | Mr. Singh    | 88       | 4    |
# MAGIC  12         | Ms. Johnson  | 88       | 4    |
# MAGIC  5          | Mr. Kim      | 85       | 5    |
# MAGIC  10         | Mrs. Davis   | 85       | 5    |
# MAGIC  1          | Dr. Brown    | 81.5     | 6    |
# MAGIC  4          | Dr. Sharma   | 80       | 7    |
# MAGIC  9          | Mr. Wilson   | 80       | 7    |
# MAGIC  14         | Ms. Verma    | NULL     | 8    |
# MAGIC  15         | Ms. Wang     | NULL     | 8    |

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT 
# MAGIC     t.teacher_id,
# MAGIC     t.name AS teacher_name,
# MAGIC     AVG(s.mark) AS avg_mark,
# MAGIC     DENSE_RANK() OVER (ORDER BY AVG(s.mark) DESC) AS rank
# MAGIC FROM 
# MAGIC     teachers t
# MAGIC LEFT JOIN 
# MAGIC     students s
# MAGIC ON 
# MAGIC     t.teacher_id = s.teacher_id
# MAGIC GROUP BY 
# MAGIC     t.teacher_id, t.name
# MAGIC ORDER BY 
# MAGIC     rank;