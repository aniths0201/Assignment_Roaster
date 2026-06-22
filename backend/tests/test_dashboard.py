from app.models.leaderboard import LeaderboardEntry
from app.models.submission import Submission, SubmissionStatus


def test_dashboard_unauthorized(client):
    assert client.get("/api/v1/dashboard").status_code == 401


def test_dashboard_empty(client, auth_headers):
    response = client.get("/api/v1/dashboard", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_submissions"] == 0
    assert data["total_points"] == 0
    assert data["rank"] is None


def test_dashboard_with_submissions(client, db, test_user, auth_headers):
    sub = Submission(
        user_id=test_user.id,
        github_url="https://github.com/test/repo",
        repo_name="test/repo",
        submitter_name="Test",
        submitter_email="test@example.com",
        status=SubmissionStatus.completed,
    )
    db.add(sub)
    db.commit()

    entry = LeaderboardEntry(user_id=test_user.id, total_points=75, submission_count=1, average_score=80.0)
    db.add(entry)
    db.commit()

    response = client.get("/api/v1/dashboard", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_submissions"] == 1
    assert data["completed_submissions"] == 1
    assert data["total_points"] == 75
