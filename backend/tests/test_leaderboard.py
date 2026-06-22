from app.models.leaderboard import LeaderboardEntry
from app.models.submission import Submission, SubmissionStatus
from app.models.feedback import Feedback


def _make_leaderboard_entry(db, user_id: int, points: int, count: int, avg: float) -> LeaderboardEntry:
    entry = LeaderboardEntry(
        user_id=user_id,
        total_points=points,
        submission_count=count,
        average_score=avg,
    )
    db.add(entry)
    db.commit()
    return entry


def test_leaderboard_empty(client):
    response = client.get("/api/v1/leaderboard")
    assert response.status_code == 200
    assert response.json() == []


def test_leaderboard_with_entries(client, db, test_user):
    _make_leaderboard_entry(db, test_user.id, 150, 3, 72.5)
    response = client.get("/api/v1/leaderboard")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["total_points"] == 150
    assert data[0]["rank"] == 1


def test_leaderboard_my_rank_unauthorized(client):
    assert client.get("/api/v1/leaderboard/me").status_code == 401


def test_leaderboard_my_rank_no_entry(client, auth_headers):
    response = client.get("/api/v1/leaderboard/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_points"] == 0
    assert data["rank"] is None


def test_leaderboard_my_rank_with_entry(client, db, test_user, auth_headers):
    _make_leaderboard_entry(db, test_user.id, 75, 1, 80.0)
    response = client.get("/api/v1/leaderboard/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total_points"] == 75
    assert data["rank"] == 1
