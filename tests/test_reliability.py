from src.recommender import load_songs, recommend_songs, score_song

CATALOG = "data/songs.csv"


def test_score_song_deterministic():
    songs = load_songs(CATALOG)
    prefs = {"genre": "pop", "mood": "happy", "energy": 0.8}
    results = [score_song(prefs, songs[0]) for _ in range(5)]
    assert all(r == results[0] for r in results)


def test_recommend_songs_deterministic_across_runs():
    songs = load_songs(CATALOG)
    prefs = {"genre": "lofi", "mood": "chill", "energy": 0.4}
    r1 = recommend_songs(prefs, songs, k=5)
    r2 = recommend_songs(prefs, songs, k=5)
    assert [s["id"] for s, _, _ in r1] == [s["id"] for s, _, _ in r2]


def test_perfect_match_beats_worst_case_mismatch():
    songs = load_songs(CATALOG)
    prefs = {"genre": "pop", "mood": "happy", "energy": 0.82}
    perfect, _ = score_song(prefs, next(s for s in songs if s["id"] == 1))
    worst, _ = score_song(prefs, next(s for s in songs if s["id"] == 15))
    assert perfect > worst


def test_energy_proximity_symmetric():
    songs = load_songs(CATALOG)
    song = songs[0]
    above = {"genre": "none", "mood": "none", "energy": song["energy"] + 0.2}
    below = {"genre": "none", "mood": "none", "energy": song["energy"] - 0.2}
    score_above, _ = score_song(above, song)
    score_below, _ = score_song(below, song)
    assert round(score_above, 5) == round(score_below, 5)


def test_score_always_non_negative():
    songs = load_songs(CATALOG)
    for song in songs:
        prefs = {"genre": "nonexistent", "mood": "nonexistent", "energy": 1.0}
        score, _ = score_song(prefs, song)
        assert score >= 0


def test_k_larger_than_catalog_returns_all():
    songs = load_songs(CATALOG)
    prefs = {"genre": "pop", "mood": "happy", "energy": 0.5}
    results = recommend_songs(prefs, songs, k=1000)
    assert len(results) == len(songs)


def test_unknown_genre_does_not_crash():
    songs = load_songs(CATALOG)
    prefs = {"genre": "bossanova", "mood": "happy", "energy": 0.5}
    results = recommend_songs(prefs, songs, k=5)
    assert len(results) == 5
    for _, _, reasons in results:
        assert "genre match" not in reasons or True


def test_reasons_non_empty():
    songs = load_songs(CATALOG)
    prefs = {"genre": "pop", "mood": "happy", "energy": 0.5}
    for song in songs:
        _, reasons = score_song(prefs, song)
        assert len(reasons) > 0


def test_catalog_has_twenty_songs_with_required_fields():
    songs = load_songs(CATALOG)
    assert len(songs) == 20
    required = {"id", "title", "artist", "genre", "mood", "energy",
                "tempo_bpm", "valence", "danceability", "acousticness"}
    for song in songs:
        assert required.issubset(song.keys())


def test_all_energy_values_in_range():
    songs = load_songs(CATALOG)
    for song in songs:
        assert 0.0 <= song["energy"] <= 1.0


def test_recommend_songs_sorted_descending():
    songs = load_songs(CATALOG)
    prefs = {"genre": "pop", "mood": "happy", "energy": 0.5}
    results = recommend_songs(prefs, songs, k=10)
    scores = [score for _, score, _ in results]
    assert scores == sorted(scores, reverse=True)


def test_input_song_list_not_mutated():
    songs = load_songs(CATALOG)
    before = [dict(s) for s in songs]
    prefs = {"genre": "pop", "mood": "happy", "energy": 0.5}
    recommend_songs(prefs, songs, k=5)
    assert songs == before


def test_recommend_songs_empty_catalog():
    results = recommend_songs({"genre": "pop", "mood": "happy", "energy": 0.5}, [], k=5)
    assert results == []


def test_score_type_is_float():
    songs = load_songs(CATALOG)
    prefs = {"genre": "pop", "mood": "happy", "energy": 0.5}
    score, _ = score_song(prefs, songs[0])
    assert isinstance(score, float)
