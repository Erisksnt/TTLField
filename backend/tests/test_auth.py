import jwt


def test_public_registration_is_disabled(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "novo@example.com",
            "username": "novo",
            "password": "Senha123",
        },
    )
    assert response.status_code == 404


def test_login_success(client, auth_token):
    email = jwt.decode(
        auth_token,
        options={"verify_signature": False},
    ).get("email")
    response = client.post(
        "/auth/login",
        json={"email": email, "password": "12345678"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()


def test_login_wrong_password(client, auth_token):
    email = jwt.decode(
        auth_token,
        options={"verify_signature": False},
    ).get("email")
    response = client.post(
        "/auth/login",
        json={"email": email, "password": "SenhaErrada123"},
    )
    assert response.status_code == 401


def test_logout_success(client, auth_token):
    response = client.post(
        "/auth/logout",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
