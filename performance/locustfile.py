import os
from locust import HttpUser, between, task


TEST_MODE = os.getenv("KANBAN_TEST_MODE", "full").lower()

USERNAME = os.getenv("KANBAN_USERNAME", "")
PASSWORD = os.getenv("KANBAN_PASSWORD", "")
PROJECT_ID = os.getenv("KANBAN_PROJECT_ID", "")


class KanbanUser(HttpUser):

    wait_time = between(0.5, 1.5)

    def on_start(self):
        self.authenticated = False

        if TEST_MODE == "public":
            self.authenticated = True
            return

        if not USERNAME or not PASSWORD:
            print("ERROR: Username and password are required.")
            return

        with self.client.post(
            "/login",
            data={
                "username": USERNAME,
                "password": PASSWORD
            },
            allow_redirects=False,
            name="Login",
            catch_response=True
        ) as response:

            if response.status_code in (302, 303):
                response.success()
                self.authenticated = True
            else:
                response.failure(
                    f"Login failed: HTTP {response.status_code}"
                )

    def get_project_params(self):
        if PROJECT_ID:
            return {"project_id": PROJECT_ID}
        return None

    # Public pages testing

    @task(5)
    def open_auth_page(self):
        if TEST_MODE != "public":
            return

        with self.client.get(
            "/auth",
            name="Open Auth Page",
            catch_response=True
        ) as response:

            if response.status_code == 200:
                response.success()
            else:
                response.failure(
                    f"Expected 200, got {response.status_code}"
                )

    @task(2)
    def load_stylesheet(self):
        if TEST_MODE != "public":
            return

        with self.client.get(
            "/static/styles.css",
            name="Load CSS",
            catch_response=True
        ) as response:

            if response.status_code == 200:
                response.success()
            else:
                response.failure(
                    f"Expected 200, got {response.status_code}"
                )

    # Full application testing

    @task(5)
    def view_projects(self):
        if TEST_MODE != "full" or not self.authenticated:
            return

        self.check_page(
            "/projects",
            "View Projects"
        )

    @task(4)
    def view_board(self):
        if TEST_MODE != "full" or not self.authenticated:
            return

        self.check_page(
            "/board/",
            "View Kanban Board",
            use_project=True
        )

    @task(2)
    def view_chat(self):
        if TEST_MODE != "full" or not self.authenticated:
            return

        self.check_page(
            "/chat/",
            "View Chat",
            use_project=True
        )

    @task(2)
    def view_notifications(self):
        if TEST_MODE != "full" or not self.authenticated:
            return

        self.check_page(
            "/notifications/",
            "View Notifications"
        )

    def check_page(self, path, name, use_project=False):

        params = self.get_project_params() if use_project else None

        with self.client.get(
            path,
            params=params,
            allow_redirects=False,
            name=name,
            catch_response=True
        ) as response:

            if response.status_code == 200:
                response.success()
            else:
                response.failure(
                    f"Expected HTTP 200, received {response.status_code}"
                )