"""
Locust load test script (Part 2) - alternative to k6.
Run locally with:
    pip install locust
    locust -f locustfile.py --host=http://localhost:5000

Then open http://localhost:8089, set:
    Number of users: 100
    Spawn rate: 10
and start the test.
"""

from locust import HttpUser, task, between


class ApiUser(HttpUser):
    wait_time = between(1, 2)

    @task(2)
    def health_check(self):
        self.client.get("/health")

    @task(5)
    def calculate(self):
        self.client.post(
            "/calculate",
            json={"operation": "add", "a": 10, "b": 20},
        )

    @task(1)
    def palindrome(self):
        self.client.get("/palindrome", params={"text": "A man a plan a canal Panama"})

    @task(1)
    def average(self):
        self.client.post("/average", json={"numbers": [1, 2, 3, 4, 5]})
