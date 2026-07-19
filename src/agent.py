"""
PlaylistAgent — three-step agentic workflow.

Step 1 (Plan)    : Gemini turns free-text vibe into {genre, mood, energy}.
Step 2 (Act)     : deterministic recommend_songs() scores the catalog.
Step 3 (Narrate) : Gemini writes a playlist narrative for the top results.
"""

import json
import re

from google import genai

from src.recommender import load_songs, recommend_songs

DEFAULT_GENRE = "pop"
DEFAULT_MOOD = "relaxed"
DEFAULT_ENERGY = 0.5

PLAN_SYSTEM_PROMPT = (
    "You convert a free-text music vibe description into a strict JSON object "
    "with exactly three fields: genre, mood, energy. "
    "genre and mood must be single lowercase words or short lowercase phrases. "
    "energy must be a float between 0.0 and 1.0. "
    "Respond with ONLY the JSON object, no markdown, no commentary."
)

NARRATE_SYSTEM_PROMPT = (
    "You are a music curator writing a short playlist narrative (150-250 words) "
    "describing the mood arc and transitions across the given ranked songs. "
    "Be evocative but concise. Do not list raw numbers; describe the feeling."
)


class PlaylistAgent:
    def __init__(self, catalog_path: str, api_key: str, model: str = "gemini-3.1-flash-lite"):
        self.catalog_path = catalog_path
        self.songs = load_songs(catalog_path)
        self.genres = {s["genre"] for s in self.songs}
        self.moods = {s["mood"] for s in self.songs}
        self.model = model
        self.client = genai.Client(api_key=api_key)

    def _extract_profile(self, vibe_text: str) -> dict:
        response = self.client.models.generate_content(
            model=self.model,
            config={"system_instruction": PLAN_SYSTEM_PROMPT},
            contents=f"Vibe: {vibe_text}",
        )
        raw = response.text or ""
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        data = json.loads(match.group(0)) if match else {}

        genre = data.get("genre")
        mood = data.get("mood")
        energy = data.get("energy")

        if genre not in self.genres:
            genre = DEFAULT_GENRE
        if mood not in self.moods:
            mood = DEFAULT_MOOD
        try:
            energy = float(energy)
            if not (0.0 <= energy <= 1.0):
                energy = DEFAULT_ENERGY
        except (TypeError, ValueError):
            energy = DEFAULT_ENERGY

        return {"genre": genre, "mood": mood, "energy": energy}

    def _get_songs(self, profile: dict, k: int = 5):
        return recommend_songs(profile, self.songs, k=k)

    def _write_narrative(self, vibe_text: str, results) -> str:
        song_lines = "\n".join(
            f"- {s['title']} by {s['artist']} ({s['genre']}, {s['mood']}, "
            f"energy {s['energy']:.2f}, score {score:.2f})"
            for s, score, _ in results
        )
        prompt = (
            f"Original vibe: \"{vibe_text}\"\n\n"
            f"Ranked songs:\n{song_lines}"
        )
        response = self.client.models.generate_content(
            model=self.model,
            config={"system_instruction": NARRATE_SYSTEM_PROMPT},
            contents=prompt,
        )
        return (response.text or "").strip()

    def curate(self, vibe_text: str, k: int = 5) -> dict:
        profile = self._extract_profile(vibe_text)
        results = self._get_songs(profile, k=k)
        narrative = self._write_narrative(vibe_text, results)
        return {"profile": profile, "results": results, "narrative": narrative}
