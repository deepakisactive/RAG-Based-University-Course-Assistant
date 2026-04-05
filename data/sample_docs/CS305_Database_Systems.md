# CS305 - Database Systems
## Lecture Notes and Study Material

### Module 1: Introduction to Databases

A **database** is an organized collection of structured information stored electronically. A **Database Management System (DBMS)** is software that interacts with users, applications, and the database itself to capture and analyze data.

**Advantages of DBMS over file systems:**
- Data independence
- Reduced data redundancy
- Improved data consistency
- Enhanced security
- Concurrent access control
- Backup and recovery

**Types of Databases:**
- Relational (SQL): MySQL, PostgreSQL, Oracle, SQL Server
- Document: MongoDB, CouchDB
- Key-Value: Redis, DynamoDB
- Graph: Neo4j, Amazon Neptune
- Columnar: Apache Cassandra, HBase

### Module 2: Relational Model

The relational model organizes data into **relations (tables)** with rows (tuples) and columns (attributes).

**Key Terminology:**
- **Relation**: a table with rows and columns
- **Tuple**: a row in a relation
- **Attribute**: a column in a relation
- **Domain**: set of allowed values for an attribute
- **Schema**: structure definition of a relation
- **Instance**: actual data stored at a given time

**Keys:**
- **Super Key**: any set of attributes that uniquely identifies a tuple
- **Candidate Key**: minimal super key
- **Primary Key**: chosen candidate key (no NULLs allowed)
- **Foreign Key**: references primary key of another relation
- **Composite Key**: primary key consisting of multiple attributes

### Module 3: SQL — Structured Query Language

SQL is the standard language for relational databases, divided into:
- **DDL** (Data Definition Language): CREATE, ALTER, DROP
- **DML** (Data Manipulation Language): SELECT, INSERT, UPDATE, DELETE
- **DCL** (Data Control Language): GRANT, REVOKE
- **TCL** (Transaction Control Language): COMMIT, ROLLBACK, SAVEPOINT

**SELECT Statement:**
```sql
SELECT column1, column2
FROM table_name
WHERE condition
GROUP BY column
HAVING group_condition
ORDER BY column ASC|DESC
LIMIT n;
```

**JOINS:**
- INNER JOIN: returns matching rows from both tables
- LEFT JOIN: all rows from left, matching from right
- RIGHT JOIN: all rows from right, matching from left
- FULL OUTER JOIN: all rows from both tables
- CROSS JOIN: Cartesian product

**Aggregate Functions:** COUNT, SUM, AVG, MIN, MAX

**Subqueries:** Nested SELECT statements used in WHERE, FROM, or SELECT clauses.

### Module 4: Database Normalization

Normalization is the process of organizing a database to reduce redundancy and improve data integrity.

**First Normal Form (1NF):**
- All attributes must be atomic (no repeating groups)
- Each row must be unique

**Second Normal Form (2NF):**
- Must be in 1NF
- Every non-key attribute must be fully functionally dependent on the entire primary key (no partial dependencies)

**Third Normal Form (3NF):**
- Must be in 2NF
- No transitive dependencies (non-key attributes depend only on the primary key)

**Boyce-Codd Normal Form (BCNF):**
- Stronger version of 3NF
- Every determinant must be a candidate key

**Fourth Normal Form (4NF):**
- Must be in BCNF
- No multi-valued dependencies

### Module 5: Transactions and ACID Properties

A **transaction** is a unit of work that must be completed entirely or not at all.

**ACID Properties:**
- **Atomicity**: All operations in a transaction succeed or all fail
- **Consistency**: Database remains in a valid state before and after transaction
- **Isolation**: Concurrent transactions don't interfere with each other
- **Durability**: Committed transactions are permanently stored

**Concurrency Control:**
- **Locking**: Shared locks (read) and Exclusive locks (write)
- **Two-Phase Locking (2PL)**: Growing phase (acquire locks) then shrinking phase (release)
- **Deadlock**: Two transactions waiting for each other's locks
- **Deadlock Prevention**: timestamps, wound-wait, wait-die protocols

**Isolation Levels:**
1. Read Uncommitted (lowest)
2. Read Committed
3. Repeatable Read
4. Serializable (highest)

### Module 6: Indexing

Indexes improve query performance by reducing the number of rows scanned.

**B-Tree Index**: Most common. Balanced tree structure. Supports range queries, equality queries, ORDER BY.

**Hash Index**: O(1) lookup for equality queries. Does NOT support range queries.

**Bitmap Index**: Efficient for low-cardinality columns (e.g., gender, status).

**Clustered vs. Non-Clustered:**
- Clustered: physically sorts table data by index key (one per table)
- Non-Clustered: separate structure with pointers to data rows

**When to Index:**
- Columns used in WHERE, JOIN, ORDER BY clauses
- High-cardinality columns
- Foreign key columns

**When NOT to Index:**
- Small tables
- Columns rarely used in queries
- Columns with many NULL values

### Course Assessment

| Component | Weight |
|-----------|--------|
| Assignments (3) | 30% |
| Midterm Exam | 25% |
| Project (ER Diagram + Implementation) | 20% |
| Final Exam | 25% |

**Project Topics** (choose one):
1. University Enrollment System
2. Hospital Management System
3. E-Commerce Platform
4. Library Management System

Project proposal due: Week 4. Final submission: Week 14.
