# SignalAI

SignalAI is a personalized GenAI intelligence digest that collects relevant AI content and career opportunities from multiple sources, uses LLMs to analyze and rank them, and delivers a concise daily email digest.

## Objective

The goal is to reduce the amount of time spent manually searching for useful GenAI information.

SignalAI will collect:

- AI blogs and RSS feeds
- GenAI YouTube videos
- GenAI GitHub projects
- AI/GenAI job opportunities from Greenhouse, Lever, and Ashby

The system will filter, analyze, rank, and summarize the most relevant items for the user.

## Architecture

```text
RSS / YouTube / GitHub / ATS
              ↓
          Ingestion
   fetch → clean → normalize
          → deduplicate
              ↓
          PostgreSQL
              ↓
        LLM Processing
   classify → summarize
   extract topics → score
              ↓
       Relevance Ranking
              ↓
         Top 10–15 Items
              ↓
       Digest Generation
              ↓
            Email
```

## Project Structure

The project follows a modular structure where each part of the application has a specific responsibility.

```text
signal-ai/
├── config/
│   ├── user_profile.example.yaml
│   └── sources.example.yaml
│
├── src/
│   └── signal_ai/
│       ├── models.py
│       ├── config.py
│       ├── pipeline.py
│       ├── cli.py
│       │
│       ├── ingestion/
│       │   └── rss.py
│       │
│       ├── processing/
│       │   ├── llm.py
│       │   └── prompts/
│       │
│       ├── ranking/
│       │   └── ranker.py
│       │
│       ├── digest/
│       │   ├── builder.py
│       │   └── email.py
│       │
│       └── database/
│           ├── db.py
│           └── repositories.py
│
├── tests/
├── README.md
├── pyproject.toml
└── uv.lock

```

config/

Contains configuration that is separate from the application code, such as the user's interests, preferred job roles, locations, and the RSS sources the system should monitor.

src/signal_ai/

Contains the main application code.

models.py — Defines the core data structures and Pydantic schemas used throughout the application.
config.py — Loads application configuration and environment variables.
pipeline.py — Orchestrates the complete daily workflow from ingestion to email delivery.
cli.py — Provides commands for running the application from the terminal.
ingestion/

Responsible for collecting information from external sources. It will initially contain the RSS connector and will later be extended with YouTube, GitHub, and ATS connectors.

processing/

Contains the LLM logic. It handles tasks such as classification, topic extraction, summarization, relevance scoring, and job analysis. Prompts are kept separately for easier iteration.

ranking/

Determines which collected items are most relevant to the user. The initial ranking will use factors such as relevance, quality, freshness, and user preferences.

digest/

Responsible for creating the final daily digest and sending it by email. The ranking layer decides what gets included, while this layer decides how it is presented.

database/

Handles PostgreSQL connections and data access. It stores collected content, processed results, user information, and digest data.

## Tools & Libraries Used

Python

Core programming language used to build the ingestion pipeline, data processing, LLM integration, ranking logic, and email workflow.

uv

Used for Python project initialization, dependency management, virtual environments, and reproducible package versions.

Pydantic

Used to define structured data models and validate data throughout the application. Since data comes from different external sources and later from LLMs, Pydantic ensures that the data follows a predictable schema before it moves to the next stage of the pipeline.

For example, all ingested content will follow a common ContentItem structure:

```
class ContentItem(BaseModel):
title: str
url: str
source: str
content_type: str
description: str | None = None
published_at: datetime | None = None
```

Pydantic will also be used later to validate structured LLM outputs.
