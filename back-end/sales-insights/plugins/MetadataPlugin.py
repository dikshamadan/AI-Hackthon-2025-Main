# plugins/metadata_plugin.py
import os
import psycopg2
from typing import Dict, Any, List
from dotenv import load_dotenv
from semantic_kernel.functions.kernel_function_decorator import kernel_function

# Load DB connection details from .env
load_dotenv()

def _postgres_kwargs() -> dict:
    """Helper to collect PostgreSQL connection params from env variables."""
    return {
        "host": os.getenv("host"),
        "port": os.getenv("port"),
        "user": os.getenv("user"),
        "password": os.getenv("password"),
        "dbname": os.getenv("database"),  # psycopg2 expects dbname
    }

class MetadataPlugin:
    """
    Plugin for retrieving PostgreSQL table metadata (column names & types).
    Registered into Semantic Kernel, so LLM can call it programmatically.
    """

    @kernel_function(
        name="get_schema",
        description="Get schema details for a given database and table."
    )
    def get_schema(self, schema_name: str, table_name: str) -> Dict[str, Any]:
        """
        Returns schema: { database, table_name, columns:[{name, type}, ...] }
        """
        conn = psycopg2.connect(**_postgres_kwargs())
        try:
            cur = conn.cursor()
            q = """
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = %s AND table_name = %s
                ORDER BY ordinal_position;
            """
            cur.execute(q, (schema_name, table_name))
            cols: List[Dict[str, Any]] = [
                {"name": c, "type": t} for (c, t) in cur.fetchall()
            ]
            cur.close()
        finally:
            conn.close()

        return {"database": _postgres_kwargs()["dbname"], "table_schema": schema_name, "table_name": table_name, "columns": cols}

