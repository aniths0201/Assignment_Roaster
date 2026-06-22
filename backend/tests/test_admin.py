def test_admin_users_requires_admin(client, auth_headers):
    response = client.get("/api/v1/admin/users", headers=auth_headers)
    assert response.status_code == 403


def test_admin_users_list(client, admin_headers, test_user):
    response = client.get("/api/v1/admin/users", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_admin_stats(client, admin_headers):
    response = client.get("/api/v1/admin/stats", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_users" in data
    assert "total_submissions" in data


def test_admin_submissions_list(client, admin_headers):
    response = client.get("/api/v1/admin/submissions", headers=admin_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_admin_leaderboard_reset(client, db, test_user, admin_headers):
    from app.models.leaderboard import LeaderboardEntry
    entry = LeaderboardEntry(user_id=test_user.id, total_points=500, submission_count=5, average_score=85.0)
    db.add(entry)
    db.commit()

    response = client.delete("/api/v1/admin/leaderboard", headers=admin_headers)
    assert response.status_code == 200

    db.refresh(entry)
    assert entry.total_points == 0


def test_admin_update_user(client, db, test_user, admin_headers):
    response = client.put(
        f"/api/v1/admin/users/{test_user.id}",
        headers=admin_headers,
        params={"is_active": False},
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False
