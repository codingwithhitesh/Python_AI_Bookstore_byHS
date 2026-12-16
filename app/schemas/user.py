from pydantic import BaseModel, ConfigDict, Field
from app.models.entities import Gender, UserStatus


class UserCreate(BaseModel):
    user_name: str = Field(min_length=3, max_length=20)
    gender: Gender = Gender.NOT_SPECIFIED
    user_status: UserStatus = UserStatus.STUDENT


class UserUpdate(UserCreate):
    pass


class UserOut(UserCreate):
    user_id: int
    model_config = ConfigDict(from_attributes=True)
