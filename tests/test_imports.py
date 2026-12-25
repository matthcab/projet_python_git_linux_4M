def test_imports():
    from src import analytics, app, data

    assert analytics.__name__ == "src.analytics"
    assert app.__name__ == "src.app"
    assert data.__name__ == "src.data"
