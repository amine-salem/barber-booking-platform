from fastapi import HTTPException, status
from uuid import UUID
from src.store_staff.domain.model import StoreStaff
from src.store_staff.repository import StoreStaffRepository
from src.stores.repository import StoreRepository
from src.users.repository import UserRepository
from src.users.domain.models import UserRole

class StoreStaffService:
    def __init__(
        self,
        store_staff_repository: StoreStaffRepository,
        store_repository: StoreRepository,
        user_repository: UserRepository,
    ):
        self.staff_repo = store_staff_repository
        self.store_repo = store_repository
        self.user_repo = user_repository

    def add_barber(self, store_id: UUID, barber_id: UUID, owner_id: UUID) -> StoreStaff:
        # Owner owns this store
        store = self.store_repo.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=404, detail="Store not found")
        if str(store.owner_id) != str(owner_id):
            raise HTTPException(status_code=403, detail="You do not own this store")

        # Target user exists
        barber = self.user_repo.get_user_by_id(barber_id)
        if not barber:
            raise HTTPException(status_code=404, detail="User not found")

        # Not already assigned
        existing = self.staff_repo.get_active_staff(store_id, barber_id)
        if existing:
            raise HTTPException(status_code=409, detail="Barber already assigned to this store")

        return self.staff_repo.add_barber(store_id, barber_id)