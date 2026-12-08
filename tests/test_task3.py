import json


def test_ticket_data_exists(raw_data_folder):
    path = raw_data_folder / "support_tickets.json"
    assert path.is_file(), "support_tickets.json was not found."
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    assert data is not None, "support_tickets.json is empty."


def test_task3_folder_exists(project_root):
    folder = project_root / "task3_ticket_intelligence"
    assert folder.is_dir(), "task3_ticket_intelligence folder was not found."