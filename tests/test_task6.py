def test_task6_folder_exists(project_root):
    folder = project_root / "task6_business_agent"
    assert folder.is_dir(), "task6_business_agent folder was not found."


def test_task6_contains_python_code(project_root):
    folder = project_root / "task6_business_agent"
    python_files = list(folder.glob("*.py"))
    assert python_files, "No Python files were found in task6_business_agent."