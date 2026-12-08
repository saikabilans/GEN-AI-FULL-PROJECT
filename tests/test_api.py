def test_main_py_exists(project_root):
    """The project should contain its main application file."""
    assert (project_root / "main.py").is_file(), "main.py was not found in the project root."


def test_main_py_mentions_fastapi(project_root):
    """Check that main.py contains the FastAPI application setup."""
    main_file = project_root / "main.py"
    source = main_file.read_text(encoding="utf-8")
    assert "FastAPI" in source, "FastAPI setup was not found in main.py."