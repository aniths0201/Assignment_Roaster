from app.services.leaderboard_service import update_leaderboard
from app.models.leaderboard import LeaderboardEntry


def test_update_leaderboard_creates_entry(db, test_user):
    update_leaderboard(db, test_user.id, 75, 80)
    entry = db.query(LeaderboardEntry).filter(LeaderboardEntry.user_id == test_user.id).first()
    assert entry is not None
    assert entry.total_points == 75
    assert entry.submission_count == 1
    assert entry.average_score == 80.0


def test_update_leaderboard_accumulates(db, test_user):
    update_leaderboard(db, test_user.id, 75, 80)
    update_leaderboard(db, test_user.id, 50, 60)
    entry = db.query(LeaderboardEntry).filter(LeaderboardEntry.user_id == test_user.id).first()
    assert entry.total_points == 125
    assert entry.submission_count == 2
    assert entry.average_score == 70.0


def test_points_formula():
    from app.services.ai_service import compute_points
    assert compute_points(95) == 100
    assert compute_points(90) == 100
    assert compute_points(89) == 75
    assert compute_points(70) == 75
    assert compute_points(69) == 50
    assert compute_points(50) == 50
    assert compute_points(49) == 25
    assert compute_points(0) == 25
