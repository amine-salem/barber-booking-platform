from tests.conftest import client

# test cases: for registeration
def test_register_new_user_success(client):
    response = client.post("/api/v1/users/register", json = {
        "email" : "amine1234@gmail.com",
        "password" : "amine1234",
        "full_name": "Mohamed Amine Salem",
        "phone" : "92336348"
    })

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "amine1234@gmail.com"
    assert data["full_name"] == "Mohamed Amine Salem"
    assert "password" not in data
    assert "password_hashed" not in data
    assert "id" in data
    assert data["role"] == "CLIENT"


def test_register_duplicate_email(client):
    client.post("/api/v1/users/register", json = {
        "email" : "test@gamil.com",
        "password" : "test12345",
        "full_name" : "test duplicate"
    })

    response = client.post("/api/v1/users/register", json = {
        "email" : "test@gamil.com",
        "password" : "different12345",
        "full_name" : "different test"
    })

    assert response.status_code == 400
    assert "already registred" in response.json()["detail"].lower()


def test_invalid_email_format(client):
    response = client.post("/api/v1/users/register", json = {
        "email" : "invalid_email_format",
        "password" : "test12345",
        "full_name" : "test duplicate"
    })

    assert response.status_code == 422
    assert "detail" in response.json()


def test_with_missing_required_fields(client):
    response = client.post("/api/v1/users/register", json = {
        "email" : "saif1234@gmail.com",
        "password" : "saif1234"
    })

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any("full_name" in str(error.get("loc", [])) for error in errors)


#test cases: for login
def test_login_success(client):
    client.post("/api/v1/users/register", json = {
        "email" : "amine1234@gmail.com",
        "password" : "amine1234",
        "full_name": "Mohamed Amine Salem",
        "phone" : "92336348"
    })

    response = client.post("/api/v1/users/login", json= {
        "email" : "amine1234@gmail.com",
        "password" : "amine1234"
    }) 

    assert response.status_code == 200
    assert "bearer" in response.json()["type"].lower()


def test_login_invalid_credentials(client):
    client.post("/api/v1/users/register", json = {
        "email" : "amine1234@gmail.com",
        "password" : "amine1234",
        "full_name": "Mohamed Amine Salem",
        "phone" : "92336348"
    })

    response = client.post("/api/v1/users/login", json= {
        "email" : "amine1234@gmail.com",
        "password" : "amine"
    })

    assert response.status_code == 401
    assert "invalid credentials" in response.json()["detail"].lower()

