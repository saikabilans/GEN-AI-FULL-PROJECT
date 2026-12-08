from backend.database import check_database_connection, execute_query

def get_database_status():
    return check_database_connection()

def get_table_names():
    return execute_query(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name",
        fetch=True,
    )