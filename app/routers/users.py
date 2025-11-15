from ..schemas import (
    UserCreate,
    CreateUserModel,
    CreateUserModel_V2,
)
from ..utils import hash
from ..database import get_db
from .. import models
from sqlalchemy.orm import Session

from fastapi import Depends, status, HTTPException, APIRouter


router = APIRouter(tags=["Users"])


@router.get(
    "/get-users/{id}", status_code=status.HTTP_200_OK, response_model=CreateUserModel_V2
)
def get_users(id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


@router.post(
    "/create-user", status_code=status.HTTP_201_CREATED, response_model=CreateUserModel
)
def create_user(user: UserCreate, db: Session = Depends(get_db)):

    try:
        existing_user = (
            db.query(models.User).filter(models.User.email == user.email).first()
        )

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="User Already Exist"
            )

        if not user.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please include your email",
            )
        if not user.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please input your password",
            )

        hashed_password = hash(user.password)
        user.password = hashed_password

        new_user = models.User(**user.model_dump())
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error: {e}"
        )
