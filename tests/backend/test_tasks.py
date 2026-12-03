"""
Tests for the in-memory tasks endpoints.
"""

PAYLOAD = {"title": "Check reorder levels", "priority": "high", "dueDate": "2026-12-15"}


class TestTasksEndpoints:
    """Test suite for /api/tasks."""

    def _create(self, client, **overrides):
        body = {**PAYLOAD, **overrides}
        response = client.post("/api/tasks", json=body)
        assert response.status_code == 201
        return response.json()

    def test_get_tasks_returns_list(self, client):
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_create_task_returns_created_task(self, client):
        task = self._create(client)
        try:
            assert task["title"] == PAYLOAD["title"]
            assert task["priority"] == "high"
            assert task["dueDate"] == "2026-12-15"
            assert task["status"] == "pending"
            assert isinstance(task["id"], int)
            assert task["id"] > 1000  # keeps clear of mock task ids
        finally:
            client.delete(f"/api/tasks/{task['id']}")

    def test_created_task_appears_in_list(self, client):
        task = self._create(client)
        try:
            ids = [t["id"] for t in client.get("/api/tasks").json()]
            assert task["id"] in ids
        finally:
            client.delete(f"/api/tasks/{task['id']}")

    def test_create_task_trims_title(self, client):
        task = self._create(client, title="  padded  ")
        try:
            assert task["title"] == "padded"
        finally:
            client.delete(f"/api/tasks/{task['id']}")

    def test_create_task_rejects_empty_title(self, client):
        response = client.post("/api/tasks", json={**PAYLOAD, "title": ""})
        assert response.status_code == 422

    def test_create_task_rejects_unknown_priority(self, client):
        response = client.post("/api/tasks", json={**PAYLOAD, "priority": "urgent"})
        assert response.status_code == 422

    def test_create_task_rejects_invalid_date(self, client):
        response = client.post("/api/tasks", json={**PAYLOAD, "dueDate": "not-a-date"})
        assert response.status_code == 422

    def test_toggle_task_flips_status(self, client):
        task = self._create(client)
        try:
            first = client.patch(f"/api/tasks/{task['id']}")
            assert first.status_code == 200
            assert first.json()["status"] == "completed"

            second = client.patch(f"/api/tasks/{task['id']}")
            assert second.json()["status"] == "pending"
        finally:
            client.delete(f"/api/tasks/{task['id']}")

    def test_delete_task_removes_it(self, client):
        task = self._create(client)
        response = client.delete(f"/api/tasks/{task['id']}")
        assert response.status_code == 200
        ids = [t["id"] for t in client.get("/api/tasks").json()]
        assert task["id"] not in ids

    def test_toggle_missing_task_returns_404(self, client):
        response = client.patch("/api/tasks/999999")
        assert response.status_code == 404

    def test_delete_missing_task_returns_404(self, client):
        response = client.delete("/api/tasks/999999")
        assert response.status_code == 404
