from sqlalchemy.orm import Session
from src.api.users.domain.user_repository import UserRepository
from src.api.users.domain.user import User
from src.api.users.infrastructure.models import UserModel
from typing import Optional, List


class UserMySQLRepository(UserRepository):
    def __init__(self, db: Session):
        self.db = db

    # =====================================================
    # CREATE
    # =====================================================
    
    def save(self, user: User) -> User:
        """Guarda un nuevo usuario (alias de create para compatibilidad)"""
        return self.create(user)

    def create(self, user: User) -> User:
        """Crea un nuevo usuario en la base de datos"""
        db_user = UserModel(
            full_name=user.full_name,
            email=user.email,
            password_hash=user.password_hash,
            role=user.role,
            supervisor_id=user.supervisor_id
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return self._to_domain(db_user)

    # =====================================================
    # READ
    # =====================================================

    def get_by_email(self, email: str) -> Optional[User]:
        """Obtiene un usuario por su email"""
        user = self.db.query(UserModel).filter(
            UserModel.email == email).first()
        return self._to_domain(user) if user else None

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Obtiene un usuario por su ID"""
        user = self.db.query(UserModel).filter(UserModel.id == user_id).first()
        return self._to_domain(user) if user else None

    def get_acuicultores_by_supervisor(self, supervisor_id: int) -> List[User]:
        """Obtiene todos los acuicultores asignados a un supervisor"""
        acuicultores = self.db.query(UserModel).filter(
            UserModel.supervisor_id == supervisor_id,
            UserModel.role == 'acuicultor'
        ).all()
        return [self._to_domain(a) for a in acuicultores]

    def list_acuicultores_by_supervisor(self, supervisor_id: int) -> List[User]:
        """Alias de get_acuicultores_by_supervisor para compatibilidad"""
        return self.get_acuicultores_by_supervisor(supervisor_id)

    def get_all(self) -> List[User]:
        """Obtiene todos los usuarios"""
        users = self.db.query(UserModel).all()
        return [self._to_domain(u) for u in users]

    def get_supervisors(self) -> List[User]:
        """Obtiene todos los supervisores"""
        supervisors = self.db.query(UserModel).filter(
            UserModel.role == 'supervisor'
        ).all()
        return [self._to_domain(s) for s in supervisors]

    def get_acuicultores(self) -> List[User]:
        """Obtiene todos los acuicultores"""
        acuicultores = self.db.query(UserModel).filter(
            UserModel.role == 'acuicultor'
        ).all()
        return [self._to_domain(a) for a in acuicultores]

    # =====================================================
    # UPDATE
    # =====================================================

    def update(self, user: User) -> User:
        """Actualiza un usuario existente"""
        db_user = self.db.query(UserModel).filter(
            UserModel.id == user.id
        ).first()
        
        if db_user:
            db_user.full_name = user.full_name
            db_user.email = user.email
            db_user.password_hash = user.password_hash
            db_user.role = user.role
            db_user.supervisor_id = user.supervisor_id
            
            self.db.commit()
            self.db.refresh(db_user)
            return self._to_domain(db_user)
        
        return None

    # =====================================================
    # DELETE
    # =====================================================

    def delete(self, user_id: int) -> bool:
        """Elimina un usuario por su ID"""
        db_user = self.db.query(UserModel).filter(
            UserModel.id == user_id
        ).first()
        
        if db_user:
            self.db.delete(db_user)
            self.db.commit()
            return True
        
        return False

    # =====================================================
    # UTILIDADES
    # =====================================================

    def exists_by_email(self, email: str) -> bool:
        """Verifica si existe un usuario con el email dado"""
        return self.db.query(UserModel).filter(
            UserModel.email == email
        ).count() > 0

    def count_acuicultores_by_supervisor(self, supervisor_id: int) -> int:
        """Cuenta los acuicultores de un supervisor"""
        return self.db.query(UserModel).filter(
            UserModel.supervisor_id == supervisor_id,
            UserModel.role == 'acuicultor'
        ).count()

    def _to_domain(self, user_model: UserModel) -> User:
        """Convierte un modelo de base de datos a entidad de dominio"""
        return User(
            id=user_model.id,
            full_name=user_model.full_name,
            email=user_model.email,
            password_hash=user_model.password_hash,
            role=(user_model.role if isinstance(user_model.role, str) 
                  else user_model.role.value),
            supervisor_id=user_model.supervisor_id,
            created_at=user_model.created_at
        )