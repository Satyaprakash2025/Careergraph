import os

from django.http import JsonResponse
from django.shortcuts import render
from neo4j import GraphDatabase
from dotenv import load_dotenv


load_dotenv()


# =========================================================
# DATABASE DRIVER
# =========================================================

def get_driver():
    return GraphDatabase.driver(
        os.getenv("COGNODB_URI"),
        auth=(
            os.getenv("COGNODB_USERNAME"),
            os.getenv("COGNODB_PASSWORD")
        )
    )


# =========================================================
# HOME PAGE
# =========================================================

def home(request):
    return render(request, "index.html")


# =========================================================
# MATCHING JOBS
# =========================================================

def matching_jobs(request):

    skills = request.GET.getlist("skills")

    if not skills:
        return JsonResponse({
            "jobs": [],
            "message": "Please select at least one skill."
        })

    driver = get_driver()

    try:

        with driver.session() as session:

            result = session.run("""
                MATCH (j:Job)<-[:REQUIRED_FOR]-(required:Skill)

                WITH
                    j,
                    collect(DISTINCT required.name) AS required_skills

                WITH
                    j,
                    required_skills,
                    size([
                        skill IN required_skills
                        WHERE skill IN $skills
                    ]) AS matching_skills

                MATCH (j)-[:AT_COMPANY]->(company:Company)
                MATCH (j)-[:LOCATED_IN]->(location:Location)

                RETURN
                    j.id AS id,
                    j.title AS title,
                    j.type AS type,
                    company.name AS company,
                    location.name AS location,
                    matching_skills,
                    size(required_skills) AS total_required_skills

                ORDER BY
                    matching_skills DESC,
                    j.title
            """, skills=skills)

            jobs = []

            for record in result:

                jobs.append({
                    "id": record["id"],
                    "title": record["title"],
                    "type": record["type"],
                    "company": record["company"],
                    "location": record["location"],
                    "matching_skills": record["matching_skills"],
                    "total_required_skills": record[
                        "total_required_skills"
                    ]
                })

        return JsonResponse({
            "jobs": jobs,
            "skills": skills
        })

    except Exception as e:

        print("Matching jobs error:", e)

        return JsonResponse({
            "jobs": [],
            "error": "Unable to connect to CareerGraph database."
        }, status=500)

    finally:
        driver.close()


# =========================================================
# SKILL NETWORK
# =========================================================

def skill_network(request):

    candidate_id = request.GET.get(
        "candidate_id",
        "candidate_1"
    )

    driver = get_driver()

    try:

        with driver.session() as session:

            result = session.run("""
                MATCH (c:Candidate {id: $candidate_id})
                      -[:HAS_SKILL]->(skill:Skill)
                      -[:RELATED_TO]->(related:Skill)
                      -[:REQUIRED_FOR]->(job:Job)
                      -[:AT_COMPANY]->(company:Company)

                RETURN DISTINCT
                    skill.name AS skill,
                    related.name AS related_skill,
                    job.title AS job,
                    company.name AS company

                ORDER BY
                    skill.name,
                    related.name,
                    job.title
            """, candidate_id=candidate_id)

            network = []

            for record in result:

                network.append({
                    "skill": record["skill"],
                    "related_skill": record["related_skill"],
                    "job": record["job"],
                    "company": record["company"]
                })

        return JsonResponse({
            "network": network
        })

    except Exception as e:

        print("Skill network error:", e)

        return JsonResponse({
            "network": [],
            "error": "Unable to load skill network."
        }, status=500)

    finally:
        driver.close()


# =========================================================
# DASHBOARD STATISTICS
# =========================================================

def dashboard_stats(request):

    candidate_id = request.GET.get(
        "candidate_id",
        "candidate_1"
    )

    skills = request.GET.getlist("skills")

    driver = get_driver()

    try:

        with driver.session() as session:

            # -------------------------------------------------
            # TOTAL CONNECTED SKILLS
            # -------------------------------------------------

            skill_result = session.run("""
                MATCH (c:Candidate {id: $candidate_id})
                      -[:HAS_SKILL]->(s:Skill)

                RETURN count(DISTINCT s) AS total_skills
            """, candidate_id=candidate_id)

            skill_record = skill_result.single()

            total_skills = (
                skill_record["total_skills"]
                if skill_record
                else 0
            )


            # -------------------------------------------------
            # MATCHING JOBS + AVERAGE MATCH
            # -------------------------------------------------

            if skills:

                job_result = session.run("""
                    MATCH (j:Job)<-[:REQUIRED_FOR]-(required:Skill)

                    WITH
                        j,
                        collect(DISTINCT required.name)
                        AS required_skills

                    WITH
                        j,
                        required_skills,

                        size([
                            skill IN required_skills
                            WHERE skill IN $skills
                        ]) AS matching_skills

                    RETURN
                        count(j) AS matching_jobs,

                        avg(
                            CASE
                                WHEN size(required_skills) = 0
                                THEN 0

                                ELSE
                                    toFloat(matching_skills)
                                    / size(required_skills)
                                    * 100
                            END
                        ) AS average_match

                """, skills=skills)

                job_record = job_result.single()

                if job_record:

                    matching_jobs = (
                        job_record["matching_jobs"]
                        or 0
                    )

                    average_match = (
                        job_record["average_match"]
                        or 0
                    )

                else:

                    matching_jobs = 0
                    average_match = 0

            else:

                matching_jobs = 0
                average_match = 0


            # -------------------------------------------------
            # RELATED SKILLS
            # -------------------------------------------------

            related_result = session.run("""
                MATCH (c:Candidate {id: $candidate_id})
                      -[:HAS_SKILL]->(:Skill)
                      -[:RELATED_TO]->(related:Skill)

                RETURN count(DISTINCT related)
                       AS related_skills
            """, candidate_id=candidate_id)

            related_record = related_result.single()

            related_skills = (
                related_record["related_skills"]
                if related_record
                else 0
            )


        # Keep percentage between 0 and 100
        average_match = round(
            min(
                max(average_match, 0),
                100
            )
        )


        return JsonResponse({

            "skills_connected": total_skills,

            "matching_jobs": matching_jobs,

            "average_match": average_match,

            "related_skills": related_skills

        })


    except Exception as e:

        print(
            "Dashboard statistics error:",
            e
        )

        return JsonResponse({

            "skills_connected": 0,

            "matching_jobs": 0,

            "average_match": 0,

            "related_skills": 0,

            "error":
                "Unable to load dashboard statistics."

        }, status=500)


    finally:
        driver.close()