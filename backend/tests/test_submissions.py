import pytest


def test_create_submission(client):
    response = client.post("/api/v1/submissions", json={
        "github_url": "https://github.com/octocat/Hello-World",
        "submitter_name": "John Doe",
        "submitter_email": "john@example.com",
    })
    assert response.status_code == 202
    data = response.json()
    assert data["github_url"] == "https://github.com/octocat/Hello-World"
    assert data["status"] == "pending"


def test_create_submission_invalid_url(client):
    response = client.post("/api/v1/submissions", json={
        "github_url": "https://evil.com/xss",
        "submitter_name": "John",
        "submitter_email": "john@example.com",
    })
    assert response.status_code == 422


def test_list_submissions_unauthorized(client):
    assert client.get("/api/v1/submissions").status_code == 401


def test_list_submissions_authorized(client, auth_headers):
    response = client.get("/api/v1/submissions", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
