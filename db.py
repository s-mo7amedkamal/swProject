import os
import pyodbc

DEFAULT_CONNECTION_STRING = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=Mohamed_Medhat;"
    "DATABASE=KanbanDB;"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)


def get_connection():
    conn_str = os.environ.get("MSSQL_CONNECTION_STRING", DEFAULT_CONNECTION_STRING)
    return pyodbc.connect(conn_str)


def _rows_to_dicts(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def query_all(sql, params=()):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        return _rows_to_dicts(cursor)


def query_one(sql, params=()):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        row = cursor.fetchone()

        if not row:
            return None

        columns = [col[0] for col in cursor.description]
        return dict(zip(columns, row))


def execute(sql, params=(), return_identity=False):
    with get_connection() as conn:
        cursor = conn.cursor()
        new_id = None

        if return_identity:
            sql_upper = sql.strip().upper()

            if sql_upper.startswith("INSERT INTO") and "OUTPUT INSERTED" not in sql_upper:
                values_idx = sql_upper.find("VALUES")

                if values_idx != -1:
                    sql = f"{sql[:values_idx].rstrip()} OUTPUT INSERTED.* {sql[values_idx:].lstrip()}"
                    cursor.execute(sql, params)
                    row = cursor.fetchone()

                    if row and row[0] is not None:
                        new_id = int(row[0])

                    conn.commit()
                    return new_id

            cursor.execute(sql, params)

            if "OUTPUT INSERTED" in sql_upper:
                identity_row = cursor.fetchone()
            else:
                cursor.execute("SELECT CAST(SCOPE_IDENTITY() AS INT)")
                identity_row = cursor.fetchone()

            if identity_row and identity_row[0] is not None:
                new_id = int(identity_row[0])

        else:
            cursor.execute(sql, params)

        conn.commit()
        return new_id


def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
        IF OBJECT_ID('dbo.users', 'U') IS NULL
        CREATE TABLE dbo.users (
            user_id INT IDENTITY(1,1) PRIMARY KEY,
            username NVARCHAR(100) NOT NULL UNIQUE,
            google_email NVARCHAR(150) NOT NULL UNIQUE,
            password_hash NVARCHAR(255) NOT NULL
        );
        """)

        cursor.execute("""
        IF OBJECT_ID('dbo.projects', 'U') IS NULL
        CREATE TABLE dbo.projects (
            project_id INT IDENTITY(1,1) PRIMARY KEY,
            admin_id INT NOT NULL,
            name NVARCHAR(150) NOT NULL,
            description NVARCHAR(MAX) NULL,
            status NVARCHAR(50) NOT NULL DEFAULT 'Active'
        );
        """)

        cursor.execute("""
        IF OBJECT_ID('dbo.project_members', 'U') IS NULL
        CREATE TABLE dbo.project_members (
            member_id INT IDENTITY(1,1) PRIMARY KEY,
            project_id INT NOT NULL,
            user_id INT NOT NULL,
            role NVARCHAR(50) NOT NULL DEFAULT 'Member'
        );
        """)

        cursor.execute("""
        IF OBJECT_ID('dbo.boards', 'U') IS NULL
        CREATE TABLE dbo.boards (
            board_id INT IDENTITY(1,1) PRIMARY KEY,
            project_id INT NOT NULL
        );
        """)

        cursor.execute("""
        IF OBJECT_ID('dbo.tasks', 'U') IS NULL
        CREATE TABLE dbo.tasks (
            task_id INT IDENTITY(1,1) PRIMARY KEY,
            project_id INT NOT NULL,
            title NVARCHAR(200) NOT NULL,
            description NVARCHAR(MAX) NULL,
            due_date NVARCHAR(50) NULL,
            status NVARCHAR(50) NOT NULL DEFAULT 'To Do',
            assigned_to NVARCHAR(150) NULL,
            files_enabled BIT NOT NULL DEFAULT 0,
            is_completed BIT NOT NULL DEFAULT 0,
            CONSTRAINT FK_tasks_projects FOREIGN KEY (project_id)
                REFERENCES dbo.projects(project_id)
        );
        """)

        cursor.execute("""
        IF OBJECT_ID('dbo.task_files', 'U') IS NULL
        CREATE TABLE dbo.task_files (
            file_id INT IDENTITY(1,1) PRIMARY KEY,
            task_id INT NOT NULL,
            uploaded_by INT NOT NULL,
            original_name NVARCHAR(255) NOT NULL,
            stored_name NVARCHAR(255) NOT NULL,
            uploaded_at DATETIME NOT NULL DEFAULT GETDATE(),
            CONSTRAINT FK_task_files_tasks FOREIGN KEY (task_id)
                REFERENCES dbo.tasks(task_id)
        );
        """)

        cursor.execute("""
        IF OBJECT_ID('dbo.task_comments', 'U') IS NULL
        CREATE TABLE dbo.task_comments (
            comment_id INT IDENTITY(1,1) PRIMARY KEY,
            task_id INT NOT NULL,
            content VARCHAR(MAX) NOT NULL,
            created_at DATETIME NOT NULL DEFAULT GETDATE(),
            FOREIGN KEY (task_id)
            REFERENCES dbo.tasks(task_id)
        );
        """)

        cursor.execute("""
        IF OBJECT_ID('dbo.chat_messages', 'U') IS NULL
        CREATE TABLE dbo.chat_messages (
            message_id INT IDENTITY(1,1) PRIMARY KEY,
            project_id INT NOT NULL,
            user_id INT NOT NULL,
            content NVARCHAR(MAX) NOT NULL,
            created_at DATETIME NOT NULL DEFAULT GETDATE(),
            CONSTRAINT FK_chat_messages_projects FOREIGN KEY (project_id)
                REFERENCES dbo.projects(project_id),
            CONSTRAINT FK_chat_messages_users FOREIGN KEY (user_id)
                REFERENCES dbo.users(user_id)
        );
        """)

        cursor.execute("""
        IF OBJECT_ID('dbo.notifications', 'U') IS NULL
        CREATE TABLE dbo.notifications (
            notification_id INT IDENTITY(1,1) PRIMARY KEY,
            user_id INT NOT NULL,
            message NVARCHAR(500) NOT NULL,
            is_read BIT NOT NULL DEFAULT 0,
            created_at DATETIME NOT NULL DEFAULT GETDATE(),
            CONSTRAINT FK_notifications_users FOREIGN KEY (user_id)
                REFERENCES dbo.users(user_id)
        );
        """)

        conn.commit()