from tests.conftest import client

class TestStoreCreation:
    """Test for POST /api/v1/stores (create store)"""

    #test 1: owner create store successfully
    def test_create_store_success(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        response = client.post("/api/v1/stores",
                            headers={"Authorization" : f"Bearer {token}"}, 
                            json={"name" : "mahrez coiff"})

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "mahrez coiff"
        assert data["is_active"] == True
        assert "id" in data
        assert "owner_id" in data


    #test 2: client tries to create a store
    def test_create_store_as_client(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        response = client.post("/api/v1/stores",
                            headers={"Authorization" : f"Bearer {token}"}, 
                            json={"name" : "mahrez coiff"})
        
        assert response.status_code == 403


    #test 3: unauthenticated tries to create sore
    def test_create_store_unauthenticated(self, client):
        response = client.post("/api/v1/stores", json={"name" : "mahrez coiff"})
        assert response.status_code == 403


    #test 4: create store with missing name (required field)
    def test_create_store_missing_name(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})

        response = client.post("/api/v1/stores",
                            headers={"Authorization" : f"Bearer {token}"}, 
                            json={})
        
        assert response.status_code == 422 # missing field


    #test 5: create store with all fields
    def test_create_store_with_all_fields(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})

        response = client.post("/api/v1/stores",
                            headers={"Authorization" : f"Bearer {token}"}, 
                            json={
                                "name": "Barbarly Store",
                                "phone": "92335923",
                                "address": "megrine, tunis",
                                "description": "you will get the best haircut ever"
                            })
        
        assert response.status_code == 201

class TestStoreListing:
    """Test for GET /api/v1/stores (get all stores)"""

    #test where there is no stores
    def test_list_all_stores_empty(self, client):
        response = client.get("/api/v1/stores")

        assert response.status_code == 200
        assert response.json() == []

    
    #test to get all stores
    def test_list_all_stores_with_data(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"}, 
                    json={"name" : "store 1"})
        
        client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"}, 
                    json={"name" : "store 2"})
        
        response = client.get("/api/v1/stores")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["name"] == "store 1"
        assert data[1]["name"] == "store 2"

    #test to get the all the active stores
    def test_list_active_stores(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name" : "active store"})

        create_response = client.post("/api/v1/stores",
                                      headers={"Authorization" : f"Bearer {token}"},
                                      json={"name" : "Inactive store"}) 
        store_id = create_response.json()["id"]
        
        #deactivate the the second store
        client.patch(f"/api/v1/stores/{store_id}/deactivate", headers={"Authorization" : f"Bearer {token}"})

        get_stores_response = client.get("/api/v1/stores")

        assert get_stores_response.status_code == 200
        data = get_stores_response.json()
        assert len(data) == 1
        assert data[0]["name"] == "active store"

class TestStoreUpdate:
    """Test for PATCH /api/v1/stores/{store_id} (update store by id)"""

    def test_update_store_success(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        create_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name" : "store 1"}
                    )
        store_id = create_response.json()["id"]
        
        patch_response = client.patch(f"/api/v1/stores/{store_id}",
                                      headers={"Authorization" : f"Bearer {token}"},
                                      json={"name" : "update name"})
        
        assert patch_response.status_code == 200
        assert patch_response.json()["name"] == "update name"
    

    def test_update_store_not_owner(self, client):
        """non owner tries to update someone else store"""
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        create_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name" : "store 1"})
        
        store_id = create_response.json()["id"]
        
        client.post("/api/v1/users/register", json={
            "email" : "attacker@gmail.com",
            "password" : "attacker1234",
            "full_name" : "attacker"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "attacker@gmail.com",
            "password" : "attacker1234"
        })

        attacker_token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {attacker_token}"})
        
        patch_response = client.patch(f"/api/v1/stores/{store_id}",
                                      headers={"Authorization" : f"Bearer {attacker_token}"}, 
                                      json={"name" : "new name"})

        assert patch_response.status_code == 403


class TestStoreDeactivate:
    """Test for PATCH /api/v1/stores/{store_id}/deactivate"""

    def test_deactivate_store_success(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        create_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name" : "store 1"})
        
        store_id = create_response.json()["id"]

        deactivate_response = client.patch(f"/api/v1/stores/{store_id}/deactivate",
                                           headers={"Authorization" : f"Bearer {token}"})

        assert deactivate_response.status_code == 200
        assert deactivate_response.json()["is_active"] == False

    def test_deactivate_store_not_owner(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        create_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name" : "store 1"})
        
        store_id = create_response.json()["id"]

        client.post("/api/v1/users/register", json={
            "email" : "attacker@gmail.com",
            "password" : "attacker1234",
            "full_name" : "attacker"
        })

        attacker_login_response = client.post("/api/v1/users/login", json={
            "email" : "attacker@gmail.com",
            "password" : "attacker1234"
        })

        attacker_token = attacker_login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {attacker_token}"})
        
        deactivate_response = client.patch(f"/api/v1/stores/{store_id}/deactivate",
                                           headers={"Authorization" : f"Bearer {attacker_token}"})
        
        assert deactivate_response.status_code == 403

    
    def test_deactivate_store_already_inactive(self, client):
        client.post("/api/v1/users/register", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234",
            "full_name" : "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email" : "amine@gmail.com",
            "password" : "amine1234"
        })

        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        create_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name" : "store 1"})
        
        store_id = create_response.json()["id"]

        client.patch(f"/api/v1/stores/{store_id}/deactivate",
                        headers={"Authorization" : f"Bearer {token}"})
        
        deactivate_response = client.patch(f"/api/v1/stores/{store_id}/deactivate",
                        headers={"Authorization" : f"Bearer {token}"})
        
        assert deactivate_response.status_code == 400
        assert "already inactive" in deactivate_response.json()["detail"].lower()
        

        
        