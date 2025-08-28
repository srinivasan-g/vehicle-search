# - generate_token()
# - validate_token()
import jwt
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv

load_dotenv()

def generate_token(user_id, password):
    # Logic for generating a token
    key = os.getenv("ACCESS_VEHICLE") # or from env
    payload = {
        "user_id": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)  # expires in 1 hour
    }
    token = jwt.encode(payload, key, algorithm="HS256")
    return token

def validate_token(token):
    # Logic for validating a token
    key = os.getenv("ACCESS_VEHICLE")
    try:
        payload = jwt.decode(token, key, algorithms=["HS256"])
        return payload["user_id"]
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

