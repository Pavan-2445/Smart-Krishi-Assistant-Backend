from pydantic import BaseModel, EmailStr, Field


class EmailOtpRequest(BaseModel):
    email: EmailStr


class VerifyOtpRequest(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=4, max_length=8)


class RegisterUserRequest(BaseModel):
    email: EmailStr
    phone_number: str = Field(min_length=8, max_length=20)
    password: str = Field(min_length=6, max_length=128)
    role: str = Field(min_length=2, max_length=80)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
