from tests.conftest import client

class TestAddBarberToStore:

    def _auth_header(self, user):
        return {"Authorization": f"Bearer {user['token']}"}

    def test_add_barber_success(self, client, store_with_owner, authenticated_barber):
        response = client.post(
            f"/api/v1/stores/{store_with_owner['store_id']}/staff",
            json={"barber_id": authenticated_barber["user_id"]},
            headers=self._auth_header({"token": store_with_owner["owner_token"]})
        )
        assert response.status_code == 201
        data = response.json()
        assert data["barber_id"] == authenticated_barber["user_id"]
        assert data["store_id"] == store_with_owner["store_id"]
        assert data["is_active"] == True

    def test_barber_appears_in_store_details(self, client, store_with_owner, authenticated_barber):
        # Assign barber
        client.post(
            f"/api/v1/stores/{store_with_owner['store_id']}/staff",
            json={"barber_id": authenticated_barber["user_id"]},
            headers=self._auth_header({"token": store_with_owner["owner_token"]})
        )
        # Check store details
        response = client.get(f"/api/v1/stores/{store_with_owner['store_id']}/details")
        assert response.status_code == 200
        barbers = response.json()["barbers"]
        assert len(barbers) == 1
        assert barbers[0]["id"] == authenticated_barber["user_id"]

    def test_non_owner_cannot_add_barber(self, client, store_with_owner, authenticated_barber, authenticated_owner2):
        response = client.post(
            f"/api/v1/stores/{store_with_owner['store_id']}/staff",
            json={"barber_id": authenticated_barber["user_id"]},
            headers=self._auth_header(authenticated_owner2)
        )
        assert response.status_code == 403

    def test_cannot_add_same_barber_twice(self, client, store_with_owner, authenticated_barber):
        owner_header = self._auth_header({"token": store_with_owner["owner_token"]})
        payload = {"barber_id": authenticated_barber["user_id"]}
        client.post(f"/api/v1/stores/{store_with_owner['store_id']}/staff", json=payload, headers=owner_header)
        response = client.post(f"/api/v1/stores/{store_with_owner['store_id']}/staff", json=payload, headers=owner_header)
        assert response.status_code == 409
        assert "already assigned" in response.json()["detail"]

    def test_store_not_found(self, client, store_with_owner, authenticated_barber):
        response = client.post(
            "/api/v1/stores/00000000-0000-0000-0000-000000000000/staff",
            json={"barber_id": authenticated_barber["user_id"]},
            headers=self._auth_header({"token": store_with_owner["owner_token"]})
        )
        assert response.status_code == 404