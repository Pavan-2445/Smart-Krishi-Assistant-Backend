import os
from datetime import datetime, timedelta, timezone
from secrets import randbelow

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv('AWS_REGION', 'ap-south-2')
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
OTP_TABLE_NAME = os.getenv('OTP_TABLE_NAME', 'OtpSessions')
OTP_EXPIRY_MINUTES = 10


_table_initialized = False


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _aws_resource_config() -> dict:
    config = {
        'service_name': 'dynamodb',
        'region_name': AWS_REGION,
    }
    if AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY:
        config['aws_access_key_id'] = AWS_ACCESS_KEY_ID
        config['aws_secret_access_key'] = AWS_SECRET_ACCESS_KEY
    return config


def _session_key(email: str, purpose: str) -> str:
    return f'{purpose}#{email.lower()}'


def _to_epoch(value: datetime) -> int:
    return int(value.timestamp())


def _ensure_otp_table() -> None:
    global _table_initialized
    if _table_initialized:
        return

    dynamodb = boto3.resource(**_aws_resource_config())
    client = dynamodb.meta.client

    try:
        client.describe_table(TableName=OTP_TABLE_NAME)
    except client.exceptions.ResourceNotFoundException:
        table = dynamodb.create_table(
            TableName=OTP_TABLE_NAME,
            KeySchema=[{'AttributeName': 'session_key', 'KeyType': 'HASH'}],
            AttributeDefinitions=[{'AttributeName': 'session_key', 'AttributeType': 'S'}],
            BillingMode='PAY_PER_REQUEST',
        )
        table.wait_until_exists()
        try:
            client.update_time_to_live(
                TableName=OTP_TABLE_NAME,
                TimeToLiveSpecification={
                    'AttributeName': 'ttl',
                    'Enabled': True,
                },
            )
        except ClientError:
            pass

    _table_initialized = True


def get_otp_table():
    _ensure_otp_table()
    dynamodb = boto3.resource(**_aws_resource_config())
    return dynamodb.Table(OTP_TABLE_NAME)


def generate_otp_code() -> str:
    return f'{randbelow(1_000_000):06d}'


def store_otp(email: str, purpose: str) -> str:
    otp = generate_otp_code()
    now = _utc_now()
    expires_at = now + timedelta(minutes=OTP_EXPIRY_MINUTES)

    get_otp_table().put_item(
        Item={
            'session_key': _session_key(email, purpose),
            'email': email.lower(),
            'purpose': purpose,
            'otp': otp,
            'otp_expires_at': _to_epoch(expires_at),
            'created_at': now.isoformat(),
            'updated_at': now.isoformat(),
            'ttl': _to_epoch(expires_at),
        },
    )
    return otp


def verify_otp(email: str, purpose: str, otp: str) -> bool:
    session_key = _session_key(email, purpose)
    now = _utc_now()
    now_epoch = _to_epoch(now)

    record = get_otp_table().get_item(Key={'session_key': session_key}).get('Item')
    if not record:
        return False

    if record.get('otp_expires_at', 0) < now_epoch:
        get_otp_table().delete_item(Key={'session_key': session_key})
        return False

    if record.get('otp') != otp.strip():
        return False

    verified_until = now + timedelta(minutes=OTP_EXPIRY_MINUTES)

    try:
        get_otp_table().update_item(
            Key={'session_key': session_key},
            UpdateExpression=(
                'SET verified_until = :verified_until, '
                'updated_at = :updated_at, '
                '#ttl = :ttl '
                'REMOVE otp, otp_expires_at'
            ),
            ConditionExpression='otp = :otp',
            ExpressionAttributeNames={
                '#ttl': 'ttl',
            },
            ExpressionAttributeValues={
                ':otp': otp.strip(),
                ':verified_until': _to_epoch(verified_until),
                ':updated_at': now.isoformat(),
                ':ttl': _to_epoch(verified_until),
            },
        )
    except ClientError as exc:
        if exc.response.get('Error', {}).get('Code') == 'ConditionalCheckFailedException':
            return False
        raise

    return True


def is_session_verified(email: str, purpose: str) -> bool:
    session_key = _session_key(email, purpose)
    now_epoch = _to_epoch(_utc_now())
    record = get_otp_table().get_item(Key={'session_key': session_key}).get('Item')
    if not record:
        return False
    return record.get('verified_until', 0) >= now_epoch


def consume_verified_session(email: str, purpose: str) -> None:
    get_otp_table().delete_item(Key={'session_key': _session_key(email, purpose)})
