import pyodbc
from config import SQL_SERVER_CONNECTION_STRING


class DBClient:
    def __init__(self):
        self.connection_string = SQL_SERVER_CONNECTION_STRING

    def connect(self):
        return pyodbc.connect(self.connection_string)

    def fetch_all(self, query, params=None):
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()

            results = []
            for row in rows:
                results.append(dict(zip(columns, row)))

            return results

    def execute(self, query, params=None):
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            conn.commit()