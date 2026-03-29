import os

import requests
from dotenv import load_dotenv

load_dotenv()

BREVO_API_KEY = os.getenv('BREVO_API_KEY')
BREVO_FROM_EMAIL = os.getenv('BREVO_FROM_EMAIL')
BREVO_SENDER_NAME = os.getenv('BREVO_SENDER_NAME', 'Smart Krishi Assistant')
BREVO_API_URL = 'https://api.brevo.com/v3/smtp/email'


class EmailDeliveryError(Exception):
    pass



def send_otp_email(recipient_email: str, otp: str, subject: str, intro: str) -> None:
    if not BREVO_API_KEY or not BREVO_FROM_EMAIL:
        raise EmailDeliveryError('Brevo email configuration is missing.')

    payload = {
        'sender': {
            'name': BREVO_SENDER_NAME,
            'email': BREVO_FROM_EMAIL,
        },
        'to': [{'email': recipient_email}],
        'subject': subject,
        'htmlContent': f'''
            <html>
              <body style="font-family: Arial, sans-serif; background:#f8fbff; color:#1f2937;">
                <div style="max-width:560px; margin:24px auto; background:#ffffff; border-radius:16px; padding:32px; border:1px solid #e5eef8;">
                  <h2 style="margin-top:0; color:#15906f;">Smart Krishi Assistant</h2>
                  <p style="font-size:16px; line-height:1.6;">{intro}</p>
                  <div style="margin:24px 0; text-align:center;">
                    <span style="display:inline-block; font-size:32px; letter-spacing:8px; font-weight:800; color:#2f7cf6; background:#eef5ff; padding:16px 24px; border-radius:20px;">{otp}</span>
                  </div>
                  <p style="font-size:14px; color:#64748b; line-height:1.6;">This OTP is valid for 10 minutes.</p>
                </div>
              </body>
            </html>
        ''',
    }

    response = requests.post(
        BREVO_API_URL,
        headers={
            'accept': 'application/json',
            'api-key': BREVO_API_KEY,
            'content-type': 'application/json',
        },
        json=payload,
        timeout=30,
    )

    if response.status_code >= 300:
        raise EmailDeliveryError(response.text or 'Unable to send OTP email.')
