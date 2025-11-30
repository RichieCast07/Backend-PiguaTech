from typing import List, Optional
from src.api.users.domain.user_repository import UserRepository
from src.api.users.domain.user import User
import bcrypt
from datetime import datetime, timezone


class UserService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def create_supervisor(self, full_name: str, email: str, password: str) -> User:
        """Crea un supervisor"""
        if self.user_repository.get_by_email(email):
            raise ValueError('Email already exists')
        
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        
        user = User(
            id=0,
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            role='supervisor',
            supervisor_id=None,
            created_at=datetime.now(timezone.utc)
        )
        return self.user_repository.create(user)

    def create_acuicultor(self, supervisor_id: int, full_name: str, email: str, password: str) -> User:
        """Crea un acuicultor asignado a un supervisor"""
        if self.user_repository.get_by_email(email):
            raise ValueError('Email already exists')
        
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        
        user = User(
            id=0,
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            role='acuicultor',
            supervisor_id=supervisor_id,
            created_at=datetime.now(timezone.utc)
        )
        return self.user_repository.create(user)

    def get_me(self, user_id: int) -> Optional[User]:
        """Obtiene el usuario actual"""
        return self.user_repository.get_by_id(user_id)

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Obtiene un usuario por ID"""
        return self.user_repository.get_by_id(user_id)

    def get_my_acuicultores(self, supervisor_id: int) -> List[User]:
        """Obtiene los acuicultores de un supervisor"""
        return self.user_repository.list_acuicultores_by_supervisor(supervisor_id)

    def get_all(self) -> List[User]:
        """Obtiene todos los usuarios"""
        return self.user_repository.get_all()

    def update_user(self, user_id: int, full_name: Optional[str] = None, 
                   email: Optional[str] = None, password: Optional[str] = None) -> User:
        """Actualiza un usuario"""
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError('User not found')
        
        if full_name:
            user.full_name = full_name
        if email:
            existing = self.user_repository.get_by_email(email)
            if existing and existing.id != user_id:
                raise ValueError('Email already exists')
            user.email = email
        if password:
            user.password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        
        return self.user_repository.update(user)

    def delete_user(self, user_id: int) -> bool:
        """Elimina un usuario"""
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise ValueError('User not found')
        
        return self.user_repository.delete(user_id)