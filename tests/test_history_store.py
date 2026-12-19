from src.database import history_store


def test_saved_search_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(history_store, "DB_PATH", tmp_path / "test.db")
    history_store.save_search("Reliance Industries")
    items = history_store.list_saved_searches()
    assert len(items) == 1
    assert items[0]["query"] == "Reliance Industries"
