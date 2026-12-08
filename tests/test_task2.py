def test_task2_folder_exists(project_root):
    folder = project_root / "task2_machine_learning"
    assert folder.is_dir(), "task2_machine_learning folder was not found."


def test_task2_contains_python_code(project_root):
    folder = project_root / "task2_machine_learning"
    python_files = list(folder.glob("*.py"))
    assert python_files, "No Python files were found in task2_machine_learning."