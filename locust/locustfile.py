from locust import HttpUser, task, between
import random

class BackendUser(HttpUser):
    wait_time = between(0.5, 2)

    @task(3)
    def place_order(self):
        self.client.get("/api/orders")

    @task(2)
    def get_users(self):
        self.client.get("/api/users")

    @task(2)
    def signup(self):
        self.client.get("/api/signup")

    @task(1)
    def health_check(self):
        self.client.get("/api/health")

    @task(1)
    def protected_route(self):
        # Try accessing auth service
        token_response = self.client.post(
            "http://auth-service:8001/auth/token",
            json={"username": f"user_{random.randint(1,100)}", "password": "password"},
            name="/auth/token"
        )
        if token_response.status_code == 200:
            token = token_response.json().get("access_token")
            self.client.get(
                "/api/protected",
                headers={"Authorization": f"Bearer {token}"},
                name="/api/protected"
            )