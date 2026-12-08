def test_task4_folder_exists(project_root):
    folder = project_root / "task4_document_analyser"
    assert folder.is_dir(), "task4_document_analyser folder was not found."


def test_documents_folder_exists(project_root):
    folder = project_root / "documents"
    assert folder.is_dir(), "documents folder was not found."