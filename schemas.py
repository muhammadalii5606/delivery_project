from pydantic import BaseModel, ConfigDict
from typing import Optional

class SignUpModel(BaseModel):
    id: Optional[int] = None
    username: str
    email: str
    password: str
    is_staff: Optional[bool] = False
    is_active: Optional[bool] = True

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "username": "muhammadali",
                "email": "muhammadalii5606@gmail.com",
                "password": "123",
                "is_staff": False,
                "is_active": True
            }
        }
    )

class Settings(BaseModel):
    authjwt_secret_key: str = '5e8f1c9ad3802c968be0b5f3630f42ecdb741dd182ab2289976bdbb8d352337c'

class LoginModel(BaseModel):
    username_or_email: str
    password: str

class OrderModel(BaseModel):
    id: Optional[int] = None
    quantity: int
    order_statuses: Optional[str] = "PENDING"
    user_id: Optional[int] = None
    product_id: int

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "quantity": 2,
                "product_id": 1
            }
        }
    )

class OrderStatusModel(BaseModel):
    order_statuses: Optional[str] = "PENDING"

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "order_statuses": "PENDING",
            }
        }
    )

class ProductModel(BaseModel):
    id: Optional[int] = None
    name: str
    price: int

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "name": "Osh (Plov)",
                "price": 35000,
            }
        }
    )