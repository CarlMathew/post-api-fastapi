from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from pydantic.types import conint


class PostBase(BaseModel):
    title: str
    content: str


class Create_Post_Schema(PostBase):
    pass


class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


class PostModel(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime
    user_id: int
    user: UserOut

    class Config:
        from_attributes = True


class PostOut(BaseModel):
    Post: PostBase
    vote: int


class Create_Post_Model(BaseModel):
    title: str
    content: str

    class Config:
        from_attributes = True


class Update_Post_Schema(PostBase):
    pass


class UserCreate(BaseModel):
    email: EmailStr
    password: str


class CreateUserModel(BaseModel):
    email: EmailStr

    class Config:
        from_attributes = True


class CreateUserModel_V2(CreateUserModel):
    created_at: datetime
    id: int

    class Config:
        from_attributes = True


class LoginModel(UserCreate):
    pass


class TokenData(BaseModel):
    id: Optional[str] = None


class Vote(BaseModel):
    post_id: int
    dir: int = Field(le=1)  # 1 for upvote, 0 for remove vote
