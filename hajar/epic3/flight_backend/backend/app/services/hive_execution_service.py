import sqlite3
import time
import logging
import os

logging.basicConfig(filename="/home/haji/sql_corrections.log", level=logging.INFO)

DB_PATH = "/home/haji/aviation.db"


class HiveExecutionService:

    @classmethod
    def execute_query(cls, hql: str) -> tuple:
        start_time = time.time()

        hql = hql.strip().rstrip(';')

        if not hql.upper().startswith(("SELECT", "WITH")):
            raise ValueError("Only SELECT or WITH queries are permitted!")

        conn = sqlite3.connect(DB_PATH)
        try:
            cursor = conn.cursor()
            cursor.execute(hql)

            columns = [desc[0].split('.')[-1] for desc in cursor.description]
            rows = cursor.fetchmany(100)
            data = [dict(zip(columns, row)) for row in rows]

            execution_time = round((time.time() - start_time) * 1000, 2)
            return columns, data, execution_time

        finally:
            conn.close()
