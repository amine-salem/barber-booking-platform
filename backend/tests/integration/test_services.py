from tests.conftest import client

class TestServiceCreation:
    """Test for POST /api/v1/stores/{store_id}/services"""

    def test_create_service_success(self,client):
        client.post("/api/v1/users/register",
                    json= {
                        "email": "amine@gmail.com",
                        "password": "amine1234",
                        "full_name": "amine salem"
                    })
        
        login_response = client.post("/api/v1/users/login",
                    json = {
                        "email": "amine@gmail.com",
                        "password": "amine1234"
                    })
        token = login_response.json()["access_token"]
        
        
        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_create_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name": "store 1"})
        
        store_id = store_create_response.json()["id"]
        
        service_create_response = client.post(f"/api/v1/stores/{store_id}/services",
                    headers={"Authorization" : f"Bearer {token}"},
                    json = {
                        "name": "normal haircut",
                        "price": 18.0,
                        "duration_minutes": 35})
        
        assert service_create_response.status_code == 201
        data = service_create_response.json()
        assert data["name"] == "normal haircut"
        assert data["price"] == 18.0
        assert data["duration_minutes"] == 35
        assert data["is_active"] == True
        

    def test_create_service_non_owner(self, client):
        #owner create store
        client.post("/api/v1/users/register",
                    json= {
                        "email": "amine@gmail.com",
                        "password": "amine1234",
                        "full_name": "amine salem"
                    })
        
        login_response = client.post("/api/v1/users/login",
                    json = {
                        "email": "amine@gmail.com",
                        "password": "amine1234"
                    })
        token = login_response.json()["access_token"]
        
        
        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_create_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name": "store 1"})
        
        store_id = store_create_response.json()["id"]

        #attacker tries to create service
        client.post("/api/v1/users/register",
                    json= {
                        "email": "attacker@gmail.com",
                        "password": "attacker1234",
                        "full_name": "attacker"
                    })
        
        login_response = client.post("/api/v1/users/login",
                    json = {
                        "email": "attacker@gmail.com",
                        "password": "attacker1234"
                    })
        attacker_token = login_response.json()["access_token"]

        service_create_response = client.post(f"/api/v1/stores/{store_id}/services",
                                              headers={"Authorization" : f"Bearer {attacker_token}"},
                                              json = {
                                                  "name": "attacker haircut",
                                                  "price": 99.99,
                                                  "duration_minutes": 15})
        
        assert service_create_response.status_code == 403


    def test_create_service_missing_field(self, client):
        client.post("/api/v1/users/register",
                    json= {
                        "email": "amine@gmail.com",
                        "password": "amine1234",
                        "full_name": "amine salem"
                    })
        
        login_response = client.post("/api/v1/users/login",
                    json = {
                        "email": "amine@gmail.com",
                        "password": "amine1234"
                    })
        token = login_response.json()["access_token"]
        
        
        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_create_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={"name": "store 1"})
        
        store_id = store_create_response.json()["id"]

        service_create_response = client.post(f"/api/v1/stores/{store_id}/services",
                                              headers={"Authorization" : f"Bearer {token}"},
                                              json = {
                                                  "price": 20,
                                                  "duration_minutes": 30
                                              })
        assert service_create_response.status_code == 422


class TestServiceListing:
    """Test for GET /api/v1/sotres/{store_id}/services"""

    def test_listing_services_empty(self, client):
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
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"}, 
                    json={"name" : "mahrez coiff"})
        store_id = create_store_response.json()["id"]
        
        listing_response = client.get(f"/api/v1/stores/{store_id}/services")
        assert listing_response.status_code == 200
        assert listing_response.json() == []


    def test_listing_service_with_data(self, client):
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
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"}, 
                    json={"name" : "mahrez coiff"})
        store_id = create_store_response.json()["id"]

        client.post(f"/api/v1/stores/{store_id}/services",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={
                        "name": "haircut",
                        "price": 18,
                        "duration_minutes": 30})
        
        client.post(f"/api/v1/stores/{store_id}/services",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={
                        "name": "kid haircut",
                        "price": 10,
                        "duration_minutes": 20})
        
        listing_response = client.get(f"/api/v1/stores/{store_id}/services")
        assert listing_response.status_code == 200
        data = listing_response.json()
        assert len(data) == 2
        assert data[0]["name"] == "haircut"
        assert data[1]["name"] == "kid haircut"
        assert data[0]["price"] == 18
        assert data[1]["price"] == 10
        assert data[0]["duration_minutes"] == 30
        assert data[1]["duration_minutes"] == 20

    def test_listing_nonexisting_store(self, client):
        store_id = "40a0aea9-c44c-48aa-b69b-ee44b9b73433/services/07bdcad0-dc4e-47a7-9c54-7c65b2374d92" #does not exist
        listing_response = client.get(f"/api/v1/stores/{store_id}/services")
        assert listing_response.status_code == 404
        assert "not found" in listing_response.json()["detail"].lower()


class TestServiceUpdate:
    """Tests for PATCH /api/v1/stores/{store_id}/services"""

    def test_service_update_successfully(self, client):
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
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"}, 
                    json={"name" : "mahrez coiff"})
        store_id = create_store_response.json()["id"]

        create_service_response = client.post(f"/api/v1/stores/{store_id}/services",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={
                        "name": "haircut",
                        "price": 18,
                        "duration_minutes": 30})
        service_id = create_service_response.json()["id"]
        
        update_response = client.patch(f"/api/v1/stores/{store_id}/services/{service_id}",
                                       headers={"Authorization" : f"Bearer {token}"},
                                       json={
                                            "name": "new haircut",
                                            "price": 99,
                                            "duration_minutes": 10})
        
        assert update_response.status_code == 200
        data = update_response.json()
        assert data["name"] == "new haircut"
        assert data["price"] == 99
        assert data["duration_minutes"] == 10

    def test_service_update_nonowner(self, client):
        # owner create service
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
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"}, 
                    json={"name" : "mahrez coiff"})
        store_id = create_store_response.json()["id"]

        create_service_response = client.post(f"/api/v1/stores/{store_id}/services",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={
                        "name": "haircut",
                        "price": 18,
                        "duration_minutes": 30})
        service_id = create_service_response.json()["id"]

        #attcker try to update the service
        client.post("/api/v1/users/register",
                    json={
                        "email": "attacker@gmail.com",
                        "password": "attacker1234",
                        "full_name": "attacker"
                    })
        
        attacker_login_response = client.post("/api/v1/users/login",
                                              json={
                                                  "email" : "attacker@gmail.com",
                                                  "password": "attacker1234"})
        
        attacker_token = attacker_login_response.json()["access_token"]

        update_response = client.patch(f"/api/v1/stores/{store_id}/services/{service_id}",
                                      headers={"Authorization" : f"Bearer {attacker_token}"},
                                      json={
                                          "name": "new haircut",
                                          "price": 50,
                                          "duration_minutes": 15})
        
        assert update_response.status_code == 403
        assert "only store owner can update services" in update_response.json()["detail"].lower()

    def test_service_update_nonexistent_service(self, client):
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
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization" : f"Bearer {token}"}, 
                    json={"name" : "mahrez coiff"})
        store_id = create_store_response.json()["id"]

        service_id = store_id #non existing service id 

        update_response = client.patch(f"/api/v1/stores/{store_id}/services/{service_id}",
                                       headers={"Authorization" : f"Bearer {token}"},
                                       json={"name": "new haircut"})
        
        assert update_response.status_code == 404
        assert "not found" in update_response.json()["detail"].lower()

class TestServiceDeactivate:
    """Tests for patch /api/v1/stores/{store_id}/services/{service_id}"""
    
    def test_deactivate_service_success(self, client):
        """Owner successfully deactivates their service"""
        # Register, login, upgrade to owner, create store
        client.post("/api/v1/users/register", json={
            "email": "amine@gmail.com",
            "password": "amine1234",
            "full_name": "amine salem"
        })
        
        login_response = client.post("/api/v1/users/login", json={
            "email": "amine@gmail.com",
            "password": "amine1234"
        })
        token = login_response.json()["access_token"]
        
        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization": f"Bearer {token}"})
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization": f"Bearer {token}"}, 
                    json={"name": "mahrez coiff"})
        store_id = create_store_response.json()["id"]
        
        # Create service
        create_service_response = client.post(
            f"/api/v1/stores/{store_id}/services",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": "haircut",
                "price": 18,
                "duration_minutes": 30
            }
        )
        service_id = create_service_response.json()["id"]
        
        # Deactivate service
        deactivate_response = client.delete(
            f"/api/v1/stores/{store_id}/services/{service_id}/deactivate",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert deactivate_response.status_code == 200
        assert deactivate_response.json()["is_active"] == False
        
        # Verify service doesn't appear in listing
        listing_response = client.get(f"/api/v1/stores/{store_id}/services")
        services = listing_response.json()
        service_ids = [s["id"] for s in services]
        assert service_id not in service_ids
    
    def test_deactivate_service_non_owner(self, client):
        """Non-owner tries to deactivate someone else's service"""
        # Owner creates service
        client.post("/api/v1/users/register", json={
            "email": "amine@gmail.com",
            "password": "amine1234",
            "full_name": "amine salem"
        })
        
        login_response = client.post("/api/v1/users/login", json={
            "email": "amine@gmail.com",
            "password": "amine1234"
        })
        token = login_response.json()["access_token"]
        
        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization": f"Bearer {token}"})
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization": f"Bearer {token}"}, 
                    json={"name": "mahrez coiff"})
        store_id = create_store_response.json()["id"]
        
        create_service_response = client.post(
            f"/api/v1/stores/{store_id}/services",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": "haircut",
                "price": 18,
                "duration_minutes": 30
            }
        )
        service_id = create_service_response.json()["id"]
        
        # Attacker tries to deactivate
        client.post("/api/v1/users/register", json={
            "email": "attacker@gmail.com",
            "password": "attacker1234",
            "full_name": "attacker"
        })
        
        attacker_login_response = client.post("/api/v1/users/login", json={
            "email": "attacker@gmail.com",
            "password": "attacker1234"
        })
        attacker_token = attacker_login_response.json()["access_token"]
        
        deactivate_response = client.delete(
            f"/api/v1/stores/{store_id}/services/{service_id}/deactivate",
            headers={"Authorization": f"Bearer {attacker_token}"}
        )
        
        assert deactivate_response.status_code == 403
        assert "owner" in deactivate_response.json()["detail"].lower()
    
    def test_deactivate_service_unauthenticated(self, client):
        """Unauthenticated request to deactivate service"""
        # Create a service first (we need valid IDs)
        client.post("/api/v1/users/register", json={
            "email": "amine@gmail.com",
            "password": "amine1234",
            "full_name": "amine salem"
        })
        
        login_response = client.post("/api/v1/users/login", json={
            "email": "amine@gmail.com",
            "password": "amine1234"
        })
        token = login_response.json()["access_token"]
        
        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization": f"Bearer {token}"})
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization": f"Bearer {token}"}, 
                    json={"name": "mahrez coiff"})
        store_id = create_store_response.json()["id"]
        
        create_service_response = client.post(
            f"/api/v1/stores/{store_id}/services",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": "haircut",
                "price": 18,
                "duration_minutes": 30
            }
        )
        service_id = create_service_response.json()["id"]
        
        # Try to deactivate without auth
        deactivate_response = client.delete(
            f"/api/v1/stores/{store_id}/services/{service_id}/deactivate"
        )
        
        assert deactivate_response.status_code == 403
    
    def test_deactivate_already_inactive_service(self, client):
        """Try to deactivate a service that's already inactive"""
        # Create and deactivate service
        client.post("/api/v1/users/register", json={
            "email": "amine@gmail.com",
            "password": "amine1234",
            "full_name": "amine salem"
        })
        
        login_response = client.post("/api/v1/users/login", json={
            "email": "amine@gmail.com",
            "password": "amine1234"
        })
        token = login_response.json()["access_token"]
        
        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization": f"Bearer {token}"})
        
        create_store_response = client.post("/api/v1/stores",
                    headers={"Authorization": f"Bearer {token}"}, 
                    json={"name": "mahrez coiff"})
        store_id = create_store_response.json()["id"]
        
        create_service_response = client.post(
            f"/api/v1/stores/{store_id}/services",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": "haircut",
                "price": 18,
                "duration_minutes": 30
            }
        )
        service_id = create_service_response.json()["id"]
        
        # Deactivate once
        client.delete(
            f"/api/v1/stores/{store_id}/services/{service_id}/deactivate",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # Try to deactivate again
        deactivate_response = client.delete(
            f"/api/v1/stores/{store_id}/services/{service_id}/deactivate",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert deactivate_response.status_code == 400
        assert "already inactive" in deactivate_response.json()["detail"].lower()