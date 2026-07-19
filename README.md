# Music Curator — Applied AI System Project

An AI-powered music recommendation web app that turns a free-text vibe description into a curated, narrated playlist. Built with Streamlit, Gemini 3.1 Flash Lite, and a deterministic Python scoring engine.

## Original Project

Extends the Module 3 command-line music recommender (20-song CSV catalog, weighted genre/mood/energy scoring, fully deterministic) by wrapping it in a three-step agentic loop powered by Gemini 3.1 Flash Lite and delivering results through a web UI.

## Agentic Workflow

| Step | Who Acts | What Happens |
|------|----------|--------------|
| Plan | Gemini 3.1 Flash Lite | Free-text vibe → structured profile `{genre, mood, energy}` |
| Act | Python (`src/recommender.py`) | `recommend_songs()` scores the catalog — no LLM |
| Narrate | Gemini 3.1 Flash Lite | Ranked songs → 150-250 word playlist narrative |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # add your GEMINI_API_KEY
streamlit run app.py
```

## Tests (no API key needed)

```bash
pytest tests/ -v
```

## Design Decisions

- **Hybrid architecture**: LLM interprets fuzzy language, Python does the ranking math — testable and deterministic.
- **Guardrails**: Gemini output for genre/mood validated against catalog vocabulary; invalid values fall back to `pop`/`relaxed`/`0.5` rather than crashing.
- **Two modes**: Agentic Playlist Curator (LLM roundtrip) vs. Direct Search (instant, no LLM call).
