# Model Card — Music Curator

## Model Details

| Field | Value |
|-------|-------|
| **Model used** | Gemini 3.1 Flash Lite (Google AI Studio) |
| **Access method** | Google Gen AI Python SDK (`google-genai`) |
| **Application** | Music Curator — Applied AI System Project |
| **Tasks** | (1) Vibe-to-profile extraction, (2) Playlist narrative generation |

## Intended Use

Two of three agentic steps use Gemini 3.1 Flash Lite: Plan (vibe text → `{genre, mood, energy}` JSON) and Narrate (ranked songs → 150-250 word narrative). Act (scoring/ranking) is deterministic Python with no LLM.

## Guardrails and Validation

- `genre` must be in the catalog's known genre list, else defaults to `pop`
- `mood` must be in the catalog's known mood list, else defaults to `relaxed`
- `energy` must be a float in `[0.0, 1.0]`, else defaults to `0.5`

## Limitations

- 20-song hand-authored catalog, limited genre vocabulary
- Genre weight (+2.0) dominates mood weight (+1.0) in scoring
- Plan step is non-deterministic across runs
- No feedback loop / session memory
- Prompt injection risk via vibe text — mitigated by output allowlist validation, not input sanitization

## Evaluation

24 automated tests (`pytest tests/ -v`) cover the deterministic scorer, no API key required. LLM steps evaluated manually only.
