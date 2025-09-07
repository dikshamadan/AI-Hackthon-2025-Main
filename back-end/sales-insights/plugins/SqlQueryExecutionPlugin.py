

# plugins/sql_plugin.py
import os
import psycopg2
from typing import Dict, Any, List
from dotenv import load_dotenv
from semantic_kernel.functions.kernel_function_decorator import kernel_function

load_dotenv()

def _postgres_kwargs() -> dict:
    return {
        "host": os.getenv("host"),
        "port": os.getenv("port"),
        "user": os.getenv("user"),
        "password": os.getenv("password"),
        "dbname": os.getenv("database"),  # psycopg2 expects "dbname" instead of "database"
    }

class SqlPlugin:
    """Plugin to execute read-only SQL queries and return rows."""

    @kernel_function(
        name="execute_query",
        description="Execute a SELECT query and return rows as JSON objects."
    )
    def execute_query(self, sql: str) -> Dict[str, Any]:
        conn = None
        cur = None
        try:
            conn = psycopg2.connect(**_postgres_kwargs())
            
            cur = conn.cursor()
            cur.execute(sql)

            if cur.description is None:
                rows: List[dict] = []
            else:
                cols = [desc[0] for desc in cur.description]
                rows = [dict(zip(cols, row)) for row in cur.fetchall()]
          
            return {"rows": rows}
        except psycopg2.Error as e:
            return {"error": str(e)}
        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()


