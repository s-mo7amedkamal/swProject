import os
import threading
import pyodbc
from config import Config


class DatabaseConnection:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(DatabaseConnection, cls).__new__(cls)
                    cls._instance.connection_string = os.environ.get(
                        "MSSQL_CONNECTION_STRING",
                        Config.MSSQL_CONNECTION_STRING,
                    )
                    cls._instance.connection = None
        return cls._instance

    def configure(self, connection_string):
        if connection_string:
            self.connection_string = os.environ.get("MSSQL_CONNECTION_STRING", connection_string)

    def get_connection(self):
        conn_str = os.environ.get("MSSQL_CONNECTION_STRING", self.connection_string)
        return pyodbc.connect(conn_str)
