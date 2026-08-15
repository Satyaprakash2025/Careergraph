import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("COGNODB_URI")
USERNAME = os.getenv("COGNODB_USERNAME")
PASSWORD = os.getenv("COGNODB_PASSWORD")

driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)


# =========================================================
# 1. CREATE CAREERGRAPH DATA
# =========================================================

def create_graph():

    with driver.session() as session:

        # -------------------------
        # Candidate
        # -------------------------
        session.run("""
            MERGE (c:Candidate {id: "candidate_1"})
            SET c.name = "Satyaprakash"
        """)

        # -------------------------
        # Skills
        # -------------------------
        session.run("""
            MERGE (python:Skill {name: "Python"})
            MERGE (django:Skill {name: "Django"})
            MERGE (sql:Skill {name: "SQL"})
            MERGE (javascript:Skill {name: "JavaScript"})
            MERGE (rest:Skill {name: "REST API"})
        """)

        # -------------------------
        # Candidate → Skills
        # -------------------------
        session.run("""
            MATCH (c:Candidate {id: "candidate_1"})
            MATCH (python:Skill {name: "Python"})
            MATCH (django:Skill {name: "Django"})
            MATCH (sql:Skill {name: "SQL"})
            MATCH (javascript:Skill {name: "JavaScript"})
            MATCH (rest:Skill {name: "REST API"})

            MERGE (c)-[:HAS_SKILL]->(python)
            MERGE (c)-[:HAS_SKILL]->(django)
            MERGE (c)-[:HAS_SKILL]->(sql)
            MERGE (c)-[:HAS_SKILL]->(javascript)
            MERGE (c)-[:HAS_SKILL]->(rest)
        """)

        # -------------------------
        # Related Skills
        # -------------------------
        session.run("""
            MATCH (python:Skill {name: "Python"})
            MATCH (django:Skill {name: "Django"})
            MATCH (rest:Skill {name: "REST API"})

            MERGE (python)-[:RELATED_TO]->(django)
            MERGE (django)-[:RELATED_TO]->(rest)
        """)

        # -------------------------
        # Companies
        # -------------------------
        session.run("""
            MERGE (wexa:Company {name: "Wexa AI"})
            MERGE (infosys:Company {name: "Infosys"})
            MERGE (accenture:Company {name: "Accenture"})
        """)

        # -------------------------
        # Locations
        # -------------------------
        session.run("""
            MERGE (hyderabad:Location {name: "Hyderabad"})
            MERGE (bangalore:Location {name: "Bengaluru"})
            MERGE (pune:Location {name: "Pune"})
        """)

        # -------------------------
        # Jobs
        # -------------------------
        session.run("""
            MERGE (job1:Job {
                id: "job_1",
                title: "Software Engineer"
            })
            SET job1.type = "Full Stack"

            MERGE (job2:Job {
                id: "job_2",
                title: "Python Developer"
            })
            SET job2.type = "Backend"

            MERGE (job3:Job {
                id: "job_3",
                title: "Full Stack Developer"
            })
            SET job3.type = "Full Stack"
        """)

        # -------------------------
        # Skills → Jobs
        # -------------------------
        session.run("""
            MATCH (python:Skill {name: "Python"})
            MATCH (django:Skill {name: "Django"})
            MATCH (sql:Skill {name: "SQL"})
            MATCH (javascript:Skill {name: "JavaScript"})
            MATCH (rest:Skill {name: "REST API"})

            MATCH (job1:Job {id: "job_1"})
            MATCH (job2:Job {id: "job_2"})
            MATCH (job3:Job {id: "job_3"})

            MERGE (python)-[:REQUIRED_FOR]->(job1)
            MERGE (django)-[:REQUIRED_FOR]->(job1)
            MERGE (sql)-[:REQUIRED_FOR]->(job1)

            MERGE (python)-[:REQUIRED_FOR]->(job2)
            MERGE (django)-[:REQUIRED_FOR]->(job2)
            MERGE (rest)-[:REQUIRED_FOR]->(job2)

            MERGE (python)-[:REQUIRED_FOR]->(job3)
            MERGE (django)-[:REQUIRED_FOR]->(job3)
            MERGE (javascript)-[:REQUIRED_FOR]->(job3)
            MERGE (sql)-[:REQUIRED_FOR]->(job3)
        """)

        # -------------------------
        # Jobs → Companies
        # -------------------------
        session.run("""
            MATCH (job1:Job {id: "job_1"})
            MATCH (job2:Job {id: "job_2"})
            MATCH (job3:Job {id: "job_3"})

            MATCH (wexa:Company {name: "Wexa AI"})
            MATCH (infosys:Company {name: "Infosys"})
            MATCH (accenture:Company {name: "Accenture"})

            MERGE (job1)-[:AT_COMPANY]->(wexa)
            MERGE (job2)-[:AT_COMPANY]->(infosys)
            MERGE (job3)-[:AT_COMPANY]->(accenture)
        """)

        # -------------------------
        # Jobs → Locations
        # -------------------------
        session.run("""
            MATCH (job1:Job {id: "job_1"})
            MATCH (job2:Job {id: "job_2"})
            MATCH (job3:Job {id: "job_3"})

            MATCH (hyderabad:Location {name: "Hyderabad"})
            MATCH (bangalore:Location {name: "Bengaluru"})
            MATCH (pune:Location {name: "Pune"})

            MERGE (job1)-[:LOCATED_IN]->(hyderabad)
            MERGE (job2)-[:LOCATED_IN]->(bangalore)
            MERGE (job3)-[:LOCATED_IN]->(pune)
        """)

        print("Complete CareerGraph data created successfully!")


# =========================================================
# 2. FIND MATCHING JOBS
# =========================================================

def find_matching_jobs(skills):

    with driver.session() as session:

        result = session.run("""
            MATCH (s:Skill)-[:REQUIRED_FOR]->(j:Job)
            WHERE s.name IN $skills

            RETURN
                j.title AS job,
                count(s) AS matching_skills

            ORDER BY matching_skills DESC
        """, skills=skills)

        print("\nMatching jobs:")

        for record in result:

            print(
                record["job"],
                "-",
                record["matching_skills"],
                "matching skills"
            )


# =========================================================
# 3. MULTI-HOP RELATED JOBS
# =========================================================

def find_related_jobs(candidate_id):

    with driver.session() as session:

        result = session.run("""
            MATCH (c:Candidate {id: $candidate_id})
                  -[:HAS_SKILL]->(s:Skill)
                  -[:RELATED_TO]->(related:Skill)
                  -[:REQUIRED_FOR]->(j:Job)
                  -[:AT_COMPANY]->(company:Company)

            RETURN DISTINCT
                j.title AS job,
                company.name AS company,
                related.name AS discovered_skill

            ORDER BY j.title
        """, candidate_id=candidate_id)

        print("\nRelated jobs discovered through skill network:")

        for record in result:

            print(
                record["job"],
                "-",
                record["company"],
                "- Related skill:",
                record["discovered_skill"]
            )


# =========================================================
# 4. RUN EVERYTHING
# =========================================================

create_graph()

find_matching_jobs(["Python", "Django"])

find_related_jobs("candidate_1")

driver.close()