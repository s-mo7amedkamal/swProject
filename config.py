import os


class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-in-production")
    TESTING = False
    DEBUG = False
    UPLOAD_FOLDER = "uploads/tasks"
    MSSQL_CONNECTION_STRING = os.environ.get(
        "MSSQL_CONNECTION_STRING",
        (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            "SERVER=Mohamed_Medhat;"
            "DATABASE=KanbanDB;"
            "Trusted_Connection=yes;"
            "Encrypt=yes;"
            "TrustServerCertificate=yes;"
        ),
    )


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret-key"
    UPLOAD_FOLDER = "uploads/test_tasks"
    MSSQL_CONNECTION_STRING = os.environ.get(
        "TEST_MSSQL_CONNECTION_STRING",
        (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            "SERVER=Mohamed_Medhat;"
            "DATABASE=KanbanTestDB;"
            "Trusted_Connection=yes;"
            "Encrypt=yes;"
            "TrustServerCertificate=yes;"
        ),
    )


class ProductionConfig(Config):
    DEBUG = False


config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
