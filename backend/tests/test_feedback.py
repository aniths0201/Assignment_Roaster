from app.models.submission import Submission, SubmissionStatus
from app.models.feedback import Feedback


def _create_completed_submission(db, user_id: int) -> tuple:
    sub = Submission(
        user_id=user_id,
        github_url="https://github.com/test/repo",
        repo_name="test/repo",
        submitter_name="Tester",
        submitter_email="tester@test.com",
        status=SubmissionStatus.completed,
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)

    fb = Feedback(
        submission_id=sub.id,
        roast_text="Your code is a mess but fixable.",
        highlights=[{"title": "Good naming", "description": "Variables are named clearly."}],
        score=72,
        leaderboard_points=75,
        ai_model_used="claude-sonnet-4-6",
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return sub, fb


def test_get_feedback_unauthorized(client):
    assert client.get("/api/v1/submissions/1/feedback").status_code == 401


def test_get_feedback_not_found(client, auth_headers):
    assert client.get("/api/v1/submissions/9999/feedback", headers=auth_headers).status_code == 404


def test_get_feedback_success(client, db, test_user, auth_headers):
    sub, fb = _create_completed_submission(db, test_user.id)
    response = client.get(f"/api/v1/submissions/{sub.id}/feedback", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["submission"]["id"] == sub.id
    assert data["feedback"]["score"] == 72
    assert data["feedback"]["leaderboard_points"] == 75
    assert len(data["feedback"]["highlights"]) == 1


def test_get_feedback_access_denied(client, db, test_user, admin_user, auth_headers):
    sub, _ = _create_completed_submission(db, admin_user.id)
    response = client.get(f"/api/v1/submissions/{sub.id}/feedback", headers=auth_headers)
    assert response.status_code == 403
