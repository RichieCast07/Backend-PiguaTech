from sqlalchemy.orm import Session
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr
from src.api.users.domain.user import User
from src.api.users.application.user_service import UserService
from src.api.users.infrastructure.adapters.user_Mysql import UserMysql
from src.core.db.connection import get_db
import os
from fastapi.security import HTTPBearer
import jwt
from typing import List, Optional

router = APIRouter(prefix="/api/users", tags=["users"])


def get_user_service(db: Session = Depends(get_db)):
    user_repo = UserMysql(db)
    return UserService(user_repo)


http_bearer = HTTPBearer()


def get_current_user(token: str = Depends(http_bearer)):
    """Extrae información del usuario desde el JWT"""
    secret_key = os.getenv("JWT_SECRET", "dev_secret")
    try:
        payload = jwt.decode(token.credentials, secret_key, algorithms=["HS256"])
        return {"id": payload["id"], "role": payload["role"]}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


# =====================================================
# SCHEMAS / REQUEST MODELS
# =====================================================

class UserCreateRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: str  # "supervisor" o "acuicultor"


class AcuicultorCreateRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str


class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    supervisor_id: Optional[int] = None


# =====================================================
# CREATE - Crear usuarios
# =====================================================

@router.post("/", status_code=201, response_model=dict)
def create_user(request: UserCreateRequest, service: UserService = Depends(get_user_service)):
    """
    Crea un usuario (supervisor o acuicultor).
    Para desarrollo/inicialización - no requiere autenticación.
    """
    try:
        if request.role == "supervisor":
            user = service.create_supervisor(
                request.full_name, request.email, request.password
            )
        elif request.role == "acuicultor":
            raise HTTPException(
                status_code=400,
                detail="Use /api/users/acuicultor endpoint para crear acuicultores"
            )
        else:
            raise HTTPException(
                status_code=400,
                detail="Rol inválido. Debe ser 'supervisor' o 'acuicultor'"
            )

        return {
            "success": True,
            "data": {
                "id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/acuicultor", status_code=201, response_model=dict)
def create_acuicultor(
    request: AcuicultorCreateRequest,
    user=Depends(get_current_user),
    service: UserService = Depends(get_user_service)
):
    """
    Crea un acuicultor asignado al supervisor autenticado.
    Solo supervisores pueden crear acuicultores.
    """
    if user["role"] != "supervisor":
        raise HTTPException(
            status_code=403, detail="Solo supervisores pueden crear acuicultores"
        )
    try:
        acuicultor = service.create_acuicultor(
            user["id"], request.full_name, request.email, request.password
        )
        return {
            "success": True,
            "data": {
                "id": acuicultor.id,
                "full_name": acuicultor.full_name,
                "email": acuicultor.email,
                "role": acuicultor.role,
                "supervisor_id": acuicultor.supervisor_id
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# =====================================================
# READ - Obtener usuarios
# =====================================================

@router.get("/me", response_model=dict)
def get_me(user=Depends(get_current_user), service: UserService = Depends(get_user_service)):
    """Obtiene información del usuario autenticado"""
    me = service.get_me(user["id"])
    if not me:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {
        "success": True,
        "data": {
            "id": me.id,
            "full_name": me.full_name,
            "email": me.email,
            "role": me.role,
            "supervisor_id": me.supervisor_id
        }
    }


@router.get("/my-acuicultores", response_model=dict)
def get_my_acuicultores(
    user=Depends(get_current_user),
    service: UserService = Depends(get_user_service)
):
    """
    Obtiene todos los acuicultores asignados al supervisor autenticado.
    Solo supervisores pueden acceder.
    """
    if user["role"] != "supervisor":
        raise HTTPException(
            status_code=403, detail="Solo supervisores pueden ver sus acuicultores"
        )
    acuicultores: List[User] = service.get_my_acuicultores(user["id"])
    return {
        "success": True,
        "data": [
            {
                "id": a.id,
                "full_name": a.full_name,
                "email": a.email,
                "role": a.role,
                "supervisor_id": a.supervisor_id
            }
            for a in acuicultores
        ]
    }


@router.get("/{user_id}", response_model=dict)
def get_user_by_id(
    user_id: int,
    current_user=Depends(get_current_user),
    service: UserService = Depends(get_user_service)
):
    """
    Obtiene un usuario por ID.
    Supervisores: pueden ver cualquier usuario
    Acuicultores: solo pueden verse a sí mismos
    """
    user = service.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Control de acceso
    if current_user["role"] == "acuicultor" and current_user["id"] != user_id:
        raise HTTPException(
            status_code=403, detail="No tienes permiso para ver este usuario"
        )

    return {
        "success": True,
        "data": {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role,
            "supervisor_id": user.supervisor_id
        }
    }


@router.get("/", response_model=dict)
def get_all_users(
    current_user=Depends(get_current_user),
    service: UserService = Depends(get_user_service)
):
    """
    Obtiene todos los usuarios.
    Solo supervisores pueden acceder.
    """
    if current_user["role"] != "supervisor":
        raise HTTPException(
            status_code=403, detail="Solo supervisores pueden ver todos los usuarios"
        )

    users: List[User] = service.get_all()
    return {
        "success": True,
        "data": [
            {
                "id": u.id,
                "full_name": u.full_name,
                "email": u.email,
                "role": u.role,
                "supervisor_id": u.supervisor_id
            }
            for u in users
        ]
    }


# =====================================================
# UPDATE - Actualizar usuarios
# =====================================================

@router.put("/{user_id}", response_model=dict)
def update_user(
    user_id: int,
    request: UserUpdateRequest,
    current_user=Depends(get_current_user),
    service: UserService = Depends(get_user_service)
):
    """
    Actualiza un usuario.
    Supervisores: pueden actualizar cualquier usuario
    Acuicultores: solo pueden actualizarse a sí mismos
    """
    # Control de acceso
    if current_user["role"] == "acuicultor" and current_user["id"] != user_id:
        raise HTTPException(
            status_code=403, detail="No tienes permiso para actualizar este usuario"
        )

    try:
        updated_user = service.update_user(
            user_id,
            full_name=request.full_name,
            email=request.email,
            password=request.password
        )
        return {
            "success": True,
            "data": {
                "id": updated_user.id,
                "full_name": updated_user.full_name,
                "email": updated_user.email,
                "role": updated_user.role,
                "supervisor_id": updated_user.supervisor_id
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{user_id}", response_model=dict)
def partial_update_user(
    user_id: int,
    request: UserUpdateRequest,
    current_user=Depends(get_current_user),
    service: UserService = Depends(get_user_service)
):
    """
    Actualización parcial de un usuario (PATCH).
    Igual que PUT pero más semántico para actualizaciones parciales.
    """
    # Control de acceso
    if current_user["role"] == "acuicultor" and current_user["id"] != user_id:
        raise HTTPException(
            status_code=403, detail="No tienes permiso para actualizar este usuario"
        )

    try:
        updated_user = service.update_user(
            user_id,
            full_name=request.full_name,
            email=request.email,
            password=request.password
        )
        return {
            "success": True,
            "data": {
                "id": updated_user.id,
                "full_name": updated_user.full_name,
                "email": updated_user.email,
                "role": updated_user.role,
                "supervisor_id": updated_user.supervisor_id
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# =====================================================
# DELETE - Eliminar usuarios
# =====================================================

@router.delete("/{user_id}", response_model=dict)
def delete_user(
    user_id: int,
    current_user=Depends(get_current_user),
    service: UserService = Depends(get_user_service)
):
    """
    Elimina un usuario.
    Solo supervisores pueden eliminar usuarios.
    No se puede eliminar a sí mismo.
    """
    if current_user["role"] != "supervisor":
        raise HTTPException(
            status_code=403, detail="Solo supervisores pueden eliminar usuarios"
        )

    if current_user["id"] == user_id:
        raise HTTPException(
            status_code=400, detail="No puedes eliminarte a ti mismo"
        )

    try:
        service.delete_user(user_id)
        return {
            "success": True,
            "message": "Usuario eliminado exitosamente"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))