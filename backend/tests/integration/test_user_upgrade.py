from tests.conftest import client

#US1 user trie upgrade to owner and success
def test_upgrade_to_owner_success(client):
    register_response = client.post("/api/v1/users/register", json={
        "email": "amine@gmail.com",
        "password": "amine1234",
        "full_name": "mohamed amine salem"
    })

    assert register_response.status_code == 201

    login_response = client.post("/api/v1/users/login", json={
        "email" : "amine@gmail.com",
        "password" : "amine1234"
    })

    token = login_response.json()["access_token"]
        
    upgrade_response = client.patch("/api/v1/users/upgrade-to-owner",
                                    headers={"Authorization" : f"Bearer {token}"}
                                    )
    
    assert upgrade_response.status_code == 200
    data = upgrade_response.json()
    assert data["role"] == "OWNER"
    assert data["email"] == "amine@gmail.com"


#US2 user already a onwer and tries to upgrade 
def test_upgrade_already_owner(client):
    client.post("/api/v1/users/register", json={
        "email": "amine@gmail.com",
        "password": "amine1234",
        "full_name": "mohamed amine salem"
    })

    login_response = client.post("/api/v1/users/login", json={
        "email" : "amine@gmail.com",
        "password" : "amine1234"
    })

    token = login_response.json()["access_token"]
    
    #first upgrade
    client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
    
    #seconde upgrade
    upgrade_response = client.patch("/api/v1/users/upgrade-to-owner",
                                    headers={"Authorization" : f"Bearer {token}"})
    
    assert upgrade_response.status_code == 200
    assert upgrade_response.json()["role"] == "OWNER"
    

#US3 user not authenticated not allowed to upgrade
def test_upgrade_without_authentication(client):
    upgrade_response = client.patch("/api/v1/users/upgrade-to-owner")

    assert upgrade_response.status_code == 403 # authentication missing

