from fastapi import APIRouter, HTTPException

from app.schemas.auth_schema import EmailOtpRequest, LoginRequest, RegisterUserRequest, ResetPasswordRequest, VerifyOtpRequest
from app.services.auth_service import create_access_token, hash_password, verify_password
from app.services.email_service import EmailDeliveryError, send_otp_email
from app.services.otp_service import consume_verified_session, is_session_verified, store_otp, verify_otp
from app.services.user_service import create_user, find_user_by_email, update_user_password

router = APIRouter(prefix='/auth', tags=['Authentication'])

REGISTER_PURPOSE = 'register'
RESET_PURPOSE = 'reset-password'


@router.post('/register/send-otp')
def send_register_otp(data: EmailOtpRequest):
    if find_user_by_email(data.email):
        raise HTTPException(status_code=400, detail='An account already exists with this email.')

    otp = store_otp(data.email, REGISTER_PURPOSE)
    try:
        send_otp_email(
            recipient_email=data.email,
            otp=otp,
            subject='Smart Krishi registration OTP',
            intro='Use this OTP to verify your email and continue creating your Smart Krishi account.',
        )
    except EmailDeliveryError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {'message': 'OTP sent to your email.'}


@router.post('/register/verify-otp')
def verify_register_otp(data: VerifyOtpRequest):
    if not verify_otp(data.email, REGISTER_PURPOSE, data.otp):
        raise HTTPException(status_code=400, detail='Invalid or expired OTP.')
    return {'message': 'Email verified successfully.'}


@router.post('/register/complete')
def complete_registration(data: RegisterUserRequest):
    if not is_session_verified(data.email, REGISTER_PURPOSE):
        raise HTTPException(status_code=400, detail='Please verify your email OTP before completing registration.')

    if find_user_by_email(data.email):
        raise HTTPException(status_code=400, detail='An account already exists with this email.')

    user = create_user(
        email=data.email,
        phone_number=data.phone_number,
        role=data.role,
        password_hash=hash_password(data.password),
    )
    consume_verified_session(data.email, REGISTER_PURPOSE)

    access_token = create_access_token({'sub': user['user_id'], 'email': user['email'], 'role': user['role']})
    return {
        'message': 'Registration completed successfully.',
        'access_token': access_token,
        'token_type': 'bearer',
        'user': {
            'user_id': user['user_id'],
            'email': user['email'],
            'phone_number': user['phone_number'],
            'role': user['role'],
        },
    }


@router.post('/login')
def login(data: LoginRequest):
    user = find_user_by_email(data.email)
    if not user or not verify_password(data.password, user['password_hash']):
        raise HTTPException(status_code=401, detail='Invalid email or password.')

    access_token = create_access_token({'sub': user['user_id'], 'email': user['email'], 'role': user['role']})
    return {
        'message': 'Login successful.',
        'access_token': access_token,
        'token_type': 'bearer',
        'user': {
            'user_id': user['user_id'],
            'email': user['email'],
            'phone_number': user.get('phone_number', ''),
            'role': user.get('role', ''),
        },
    }


@router.post('/forgot-password/send-otp')
def send_reset_otp(data: EmailOtpRequest):
    if not find_user_by_email(data.email):
        raise HTTPException(status_code=404, detail='No account found for this email.')

    otp = store_otp(data.email, RESET_PURPOSE)
    try:
        send_otp_email(
            recipient_email=data.email,
            otp=otp,
            subject='Smart Krishi password reset OTP',
            intro='Use this OTP to verify your email and reset your Smart Krishi password.',
        )
    except EmailDeliveryError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {'message': 'OTP sent to your email.'}


@router.post('/forgot-password/verify-otp')
def verify_reset_otp(data: VerifyOtpRequest):
    if not verify_otp(data.email, RESET_PURPOSE, data.otp):
        raise HTTPException(status_code=400, detail='Invalid or expired OTP.')
    return {'message': 'OTP verified successfully.'}


@router.post('/forgot-password/reset')
def reset_password(data: ResetPasswordRequest):
    if not is_session_verified(data.email, RESET_PURPOSE):
        raise HTTPException(status_code=400, detail='Please verify your OTP before resetting password.')

    user = find_user_by_email(data.email)
    if not user:
        raise HTTPException(status_code=404, detail='No account found for this email.')

    update_user_password(user['user_id'], hash_password(data.password))
    consume_verified_session(data.email, RESET_PURPOSE)
    return {'message': 'Password reset successful.'}
