from decimal import Decimal
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class Register(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class Login(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)

class Amount(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

class Transfer(Amount):
    recipient_account_number: str = Field(min_length=8, max_length=20)
