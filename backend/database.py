import os
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor

load_dotenv()  

def get_connection():
    """Open a connection to the configured PostgreSQL database."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "enterprise_ai_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
    )

def execute_query(query, parameters=None, fetch=False):
    """Run a parameterized SQL query and close the connection safely."""
    connection = get_connection()
    try:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, parameters or ())
            if fetch:
                return [dict(row) for row in cursor.fetchall()]
            connection.commit()
            return {"row_count": cursor.rowcount}
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

def check_database_connection():
    """Return the PostgreSQL connection status."""
    try:
        rows = execute_query("SELECT version() AS version", fetch=True)
        return {"status": "connected", "version": rows[0]["version"]}
    except Exception as error:
        return {"status": "error", "message": str(error)}
