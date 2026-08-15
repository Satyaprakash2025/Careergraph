# CareerGraph – Intelligent Job & Skill Explorer

CareerGraph is a graph-powered job discovery application built using Django and CognoDB.

It helps users discover job opportunities based on their existing skills and explores related skills through a connected skill network.

---

## 🚀 Features

- Skill-based job matching
- Interactive skill selection
- Job match percentage
- Candidate skill dashboard
- Related skill discovery
- Multi-hop graph traversal
- Company and location relationships
- Loading and empty states
- Database error handling
- Parameterized Cypher queries
- CognoDB Cloud integration
- Responsive web interface

---

## 🧩 Problem Statement

Traditional job search systems often treat skills as independent filters.

For example, if a candidate knows:

Python → Django → REST API

a traditional relational query may simply search for jobs containing those exact skills.

However, skills are naturally connected.

A candidate's Python knowledge can lead to Django, Django can be related to REST APIs, and those skills can connect to different job opportunities.

CareerGraph uses a graph database to represent and traverse these relationships.

---

## 🕸️ Why a Graph Database?

A graph database is appropriate for CareerGraph because the core problem is about relationships between entities.

The application contains relationships such as:

Candidate → HAS_SKILL → Skill

Skill → RELATED_TO → Skill

Skill → REQUIRED_FOR → Job

Job → AT_COMPANY → Company

Job → LOCATED_IN → Location

This allows the application to perform multi-hop traversals across the skill network.

For example:

Candidate
→ Python
→ Django
→ REST API
→ Python Developer
→ Company

This type of connected traversal is a natural graph operation.

As the application grows, the graph can support additional relationships such as:

- Similar skills
- Skill prerequisites
- Candidate-to-job relationships
- Company-to-company relationships
- Job recommendations
- Location relationships

---

# 🏗️ Graph Data Model

## Nodes

### Candidate

Represents a job seeker.

Example properties:

```text
id
name