def test_task5_folder_exists(project_root):
    folder = project_root / "task5_rag_assistant"
    assert folder.is_dir(), "task5_rag_assistant folder was not found."


def test_task5_contains_python_code(project_root):
    folder = project_root / "task5_rag_assistant"
    python_files = list(folder.glob("*.py"))
    assert python_files, "No Python files were found in task5_rag_assistant."
