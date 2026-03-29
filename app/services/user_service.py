import os
from datetime import datetime, timezone
from uuid import uuid4

import boto3
from boto3.dynamodb.conditions import Key
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv('AWS_REGION', 'ap-south-2')
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
USERS_TABLE_NAME = os.getenv('USERS_TABLE_NAME', 'Users')
EMAIL_INDEX_NAME = os.getenv('USERS_EMAIL_INDEX_NAME', 'email-index')


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()



def get_users_table():
    resource_config = {
        'service_name': 'dynamodb',
        'region_name': AWS_REGION,
    }
    if AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY:
        resource_config['aws_access_key_id'] = AWS_ACCESS_KEY_ID
        resource_config['aws_secret_access_key'] = AWS_SECRET_ACCESS_KEY

    dynamodb = boto3.resource(**resource_config)
    return dynamodb.Table(USERS_TABLE_NAME)



def find_user_by_email(email: str):
    table = get_users_table()
    response = table.query(
        IndexName=EMAIL_INDEX_NAME,
        KeyConditionExpression=Key('email').eq(email.lower()),
        Limit=1,
    )
    items = response.get('Items', [])
    return items[0] if items else None



def create_user(*, email: str, phone_number: str, role: str, password_hash: str):
    table = get_users_table()
    user = {
        'user_id': str(uuid4()),
        'email': email.lower(),
        'phone_number': phone_number,
        'role': role,
        'password_hash': password_hash,
        'email_verified': True,
        'created_at': _utc_now_iso(),
        'updated_at': _utc_now_iso(),
    }
    table.put_item(Item=user)
    return user



def update_user_password(user_id: str, password_hash: str):
    table = get_users_table()
    table.update_item(
        Key={'user_id': user_id},
        UpdateExpression='SET password_hash = :password_hash, updated_at = :updated_at',
        ExpressionAttributeValues={
            ':password_hash': password_hash,
            ':updated_at': _utc_now_iso(),
        },
    )
