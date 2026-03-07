from tests.conftest import client, store_with_owner, authenticated_barber

class TestWorkingHoursCreation:
    """Test for POST /api/v1/stores/{store_id}/working_hours"""

    def test_create_store_level_success(self, client, store_with_owner):

        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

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
        assert data["barber_id"] is None

    
    def test_create_barber_level_success(self, client, store_with_owner, authenticated_barber):

        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]
        barber_id = authenticated_barber["user_id"]      

        Hour_create_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
                                           headers={"Authorization" : f"Bearer {token}"},
                                           json={
                                               "day_of_week": 3,
                                               "start_time": "12:30",
                                               "end_time": "17:00",
                                               "barber_id": f"{barber_id}" })
        
        assert Hour_create_response.status_code == 201
        data = Hour_create_response.json()
        assert data["day_of_week"] == 3
        assert data["barber_id"] == barber_id

    
    def test_create_duplicate_hours_same_day(self, client, store_with_owner):
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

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


    def test_create_invalid_time_range(self, client, store_with_owner):
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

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

    
    def test_create_hours_non_owner(self, client, store_with_owner, authenticated_barber):
        store_id = store_with_owner["store_id"]
        non_owner_token= authenticated_barber["token"]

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

    def test_list_store_hours_empty(self, client, store_with_owner):
        """List working hours for store with no hours set"""
        store_id = store_with_owner["store_id"]
        
        # List hours (should be empty)
        response = client.get(f"/api/v1/stores/{store_id}/working_hours")
        
        print(response.json())
        assert response.status_code == 200
        assert response.json() == []


    def test_list_store_hours_only_store_level(self, client, store_with_owner):
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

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
 

    def test_list_barber_hours(self, client, store_with_owner, authenticated_barber):
        store_id = store_with_owner["store_id"]
        barber_id = authenticated_barber["user_id"]
        token = store_with_owner["owner_token"]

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

    def test_update_hours_successfully(self, client, store_with_owner):
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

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

    
    def test_update_hours_non_owner(self, client, store_with_owner, authenticated_barber):
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

        #create working hours
        create_hours_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00"})
        hours_id = create_hours_response.json()["id"]

        non_owner_token = authenticated_barber["token"]
        response = client.patch(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                headers={"Authorization" : f"Bearer {non_owner_token}"},
                                json = {
                                    "start_time": "10:00"})
        
        assert response.status_code == 403


    def test_update_hours_invalid_time(self, client, store_with_owner):
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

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
                                    "start_time": "18:00"})
        
        assert response.status_code == 400
        assert "end_time must be after start_time" in response.json()["detail"].lower()


class TestWorkingHoursDelete:
    """Tests for DELETE /api/v1/stores/{store_id}/working-hours/{hours_id}"""
    
    def test_delete_hours_success(self, client, store_with_owner):
        """Owner deletes working hours"""
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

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


    
    def test_delete_hours_non_owner(self, client, store_with_owner, authenticated_barber):
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]

        #create working hours
        create_hours_response = client.post(f"/api/v1/stores/{store_id}/working_hours",
            headers={"Authorization" : f"Bearer {token}"},
            json={
                "day_of_week": 1,
                "start_time": "09:00",
                "end_time": "17:00"})
        hours_id = create_hours_response.json()["id"]

        #create non owner
        non_owner_token = authenticated_barber["token"]

        response = client.delete(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                 headers={"Authorization" : f"Bearer {non_owner_token}"})
        
        assert response.status_code == 403
    
    def test_delete_nonexistent_hours(self, client, store_with_owner):
        """Try to delete hours that don't exist"""
        store_id = store_with_owner["store_id"]
        token = store_with_owner["owner_token"]
        hours_id = store_id
        response = client.delete(f"/api/v1/stores/{store_id}/working_hours/{hours_id}",
                                 headers={"Authorization" : f"Bearer {token}"})
        
        assert response.status_code == 404