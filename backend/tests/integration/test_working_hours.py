from tests.conftest import client

class TestWorkingHoursCreation:
    """Test for POST /api/v1/stores/{store_id}/working_hours"""

    def test_create_store_level_success(self, client):

        #Register, login, upgrade, create store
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        Hour_create_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
                                           headers={"Authorization" : f"Bearer {token}"},
                                           json={
                                               "day_of_week": 1,
                                               "start_time": "09:00",
                                               "end_time": "18:00"})
        assert Hour_create_response.status_code == 201
        data = Hour_create_response.json()
        assert data["store_id"] == store_id
        assert data["day_of_week"] == 1
        assert data["start_time"] == "09:00:00"
        assert data["end_time"] == "18:00:00"
        assert data["barber_id"] is None
        assert data["is_active"] == True

    
    def test_create_barber_level_success(self, client):

        #Setup: owner, store, and barber
        client.post("/api/v1/users/register", json={
            "email": "amine@gmail.com",
            "password": "amine1234",
            "full_name": "amine salem"
        })

        owner_login_response = client.post("/api/v1/users/login", json={
            "email": "amine@gmail.com",
            "password": "amine1234"
        })
        owner_token = owner_login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {owner_token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {owner_token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        client.post("/api/v1/users/register", json={
            "email": "barber@gmail.com",
            "password": "barber1234",
            "full_name": "barber"})

        barber_login_response = client.post("/api/v1/users/login", json={
            "email": "barber@gmail.com",
            "password": "barber1234"})

        barber_id = barber_login_response.json()["user"]["id"]        

        
        Hour_create_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
                                           headers={"Authorization" : f"Bearer {owner_token}"},
                                           json={
                                               "day_of_week": 3,
                                               "start_time": "12:30",
                                               "end_time": "17:00",
                                               "barber_id": f"{barber_id}" })
        
        assert Hour_create_response.status_code == 201
        data = Hour_create_response.json()
        assert data["day_of_week"] == 3
        assert data["barber_id"] == barber_id

    
    def test_create_duplicate_hours_same_day(self, client):

        #Register, login, upgrade, create store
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        client.post(f"/api/v1/stores/{store_id}/working_hours",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={
                        "day_of_week": 1,
                        "start_time": "09:00",
                        "end_time": "18:00"})
        
        #create duplication
        response = client.post(f"/api/v1/stores/{store_id}/working_hours",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={
                        "day_of_week": 1,
                        "start_time": "08:00",
                        "end_time": "17:00"})
        assert response.status_code == 400
        assert "already exist" in response.json()["detail"].lower()


    def test_create_invalid_time_range(self, client):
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        response = client.post(f"/api/v1/stores/{store_id}/working_hours",
                    headers={"Authorization" : f"Bearer {token}"},
                    json={
                        "day_of_week": 1,
                        "start_time": "17:00",
                        "end_time": "09:00"})       
 
        print(response.json())
        assert response.status_code == 422
        assert "end_time must be after the start time" in response.json()["detail"][0]["msg"].lower()

    
    def test_create_hours_non_owner(self, client):
        #owner, store
        client.post("/api/v1/users/register",
                    json = {
                        "email": "amine1234@gmail.com",
                        "password": "amine1234",
                        "full_name": "amine salem"})
        
        login_response = client.post("/api/v1/users/login",
                                     json ={
                                         "email": "amine1234@gmail.com",
                                         "password": "amine1234"})
        
        owner_token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                     headers = {"Authorization" : f"Bearer {owner_token}"})
        
        create_store_response = client.post("/api/v1/stores",
                                            headers = {"Authorization" : f"Bearer {owner_token}"},
                                            json={"name": "Barbarly Store"})

        store_id = create_store_response.json()["id"]

        #non owner, create hours
        client.post("/api/v1/users/register",
                    json = {
                        "email": "saif@gmail.com",
                        "password": "saif1234",
                        "full_name": "saif salem"})
        
        login_response = client.post("/api/v1/users/login",
                                     json ={
                                         "email": "saif@gmail.com",
                                         "password": "saif1234"})
        
        non_owner_token = login_response.json()["access_token"]

        create_hours_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
                                            headers = {"Authorization" : f"Bearer {non_owner_token}"},
                                            json={
                                                "day_of_week": 1,
                                                "start_time": "08:00",
                                                "end_time": "09:00"})
        
        assert create_hours_response.status_code == 403
        assert "only owner can set working hour" in create_hours_response.json()["detail"].lower()


class TestWorkingHoursListing:
    """Test for GEt /api/v1/stores/{store_id}/working_hours"""

    def test_list_store_hours_empty(self, client):
        """List working hours for store with no hours set"""
        # Create store
        client.post("/api/v1/users/register", json={
            "email": "owner@example.com",
            "password": "testpass123",
            "full_name": "Owner"
        })
        
        login_response = client.post("/api/v1/users/login", json={
            "email": "owner@example.com",
            "password": "testpass123"
        })
        token = login_response.json()["access_token"]
        
        client.patch(
            "/api/v1/users/upgrade-to-owner",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        store_response = client.post(
            "/api/v1/stores",
            headers={"Authorization": f"Bearer {token}"},
            json={"name": "Test Store"}
        )
        store_id = store_response.json()["id"]
        
        # List hours (should be empty)
        response = client.get(f"/api/v1/stores/{store_id}/working_hours")
        
        print(response.json())
        assert response.status_code == 200
        assert response.json() == []


    def test_list_store_hours_only_store_level(self, client):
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00"})

        response = client.get(f"/api/v1/stores/{store_id}/working_hours")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["day_of_week"] == 1
        assert data[0]["start_time"] == "09:00:00"
        assert data[0]["end_time"] == "17:00:00"
        assert data[0]["is_active"] == True
        assert data[0]["barber_id"] is None       
 

    def test_list_barber_hours(self, client):
        client.post("/api/v1/users/register", json={
            "email": "amine@gmail.com",
            "password": "amine1234",
            "full_name": "amine salem"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email": "amine@gmail.com",
            "password": "amine1234"
        })
        barber_id = login_response.json()["user"]["id"]
        token = login_response.json()["access_token"]

        client.patch("/api/v1/users/upgrade-to-owner",
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00",
                "barber_id": f"{barber_id}"})
        
        # List barber hours
        response = client.get(f"/api/v1/stores/{store_id}/working_hours/barbers/{barber_id}")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["barber_id"] == barber_id
        assert data[0]["day_of_week"] == 1
        assert data[0]["start_time"] == "09:00:00"
        assert data[0]["end_time"] == "17:00:00"


class TestWorkingHoursUpdate:
    """Tests For PATCH /api/v1/stores/{store_id}/working_hours/{hours_id}"""

    def test_update_hours_successfully(self, client):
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        create_hours_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00"})
        
        hours_id = create_hours_response.json()["id"]
        
        response = client.patch(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                headers={"Authorization" : f"Bearer {token}"},
                                json = {
                                    "start_time": "10:00"})
        
        assert response.status_code == 200
        assert response.json()["start_time"] == "10:00:00"

    
    def test_update_hours_non_owner(self, client):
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        create_hours_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00"})
        hours_id = create_hours_response.json()["id"]

        #create non owner
        client.post("/api/v1/users/register", json={
            "email": "attacker@gmail.com",
            "password": "attacker1234",
            "full_name": "attacker"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email": "attacker@gmail.com",
            "password": "attacker1234"
        })
        attacker_token = login_response.json()["access_token"]
        response = client.patch(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                headers={"Authorization" : f"Bearer {attacker_token}"},
                                json = {
                                    "start_time": "10:00"})
        
        assert response.status_code == 403


    def test_update_hours_invalid_time(self, client):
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        create_hours_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00"})
        
        hours_id = create_hours_response.json()["id"]
        
        response = client.patch(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                headers={"Authorization" : f"Bearer {token}"},
                                json = {
                                    "end_time": "10:00",
                                    "start_time": "18:00"})
        
        assert response.status_code == 422 #works only when we send the end_time and start_time 


class TestWorkingHoursDelete:
    """Tests for DELETE /api/v1/stores/{store_id}/working-hours/{hours_id}"""
    
    def test_delete_hours_success(self, client):
        """Owner deletes working hours"""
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        create_hours_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00"})
        hours_id = create_hours_response.json()["id"]

        response = client.delete(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                 headers={"Authorization" : f"Bearer {token}"})
        
        assert response.status_code == 200


    
    def test_delete_hours_non_owner(self, client):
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]

        #create working hours
        create_hours_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00"})
        hours_id = create_hours_response.json()["id"]

        #create non owner
        client.post("/api/v1/users/register", json={
            "email": "attacker@gmail.com",
            "password": "attacker1234",
            "full_name": "attacker"
        })

        login_response = client.post("/api/v1/users/login", json={
            "email": "attacker@gmail.com",
            "password": "attacker1234"
        })
        attacker_token = login_response.json()["access_token"]

        response = client.delete(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                 headers={"Authorization" : f"Bearer {attacker_token}"})
        
        assert response.status_code == 403
    
    def test_delete_nonexistent_hours(self, client):
        """Try to delete hours that don't exist"""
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
                    headers={"Authorization" : f"Bearer {token}"})
        
        store_creation_response = client.post("/api/v1/stores",
                                     headers={"Authorization" : f"Bearer {token}"},
                                     json = {"name": "Hama store"})
        store_id = store_creation_response.json()["id"]
        hours_id = store_id
        response = client.delete(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                 headers={"Authorization" : f"Bearer {token}"})
        
        assert response.status_code == 404