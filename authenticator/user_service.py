# - register_user()
# - login_user()
# - reset_password()


from authenticator.utils import check_password, find_user_by_username, hash_password
from authenticator.token_service import generate_token


def register_user(user, password):
    # Logic for registering a user
    user_data = {
        "username": user,
        "password": password
    }
    
    try:
        user_data["password"] = hash_password(password)
    except Exception as e:
        print(f"Error hashing password: {e}")
        return None

    # Save user_data to a database or in-memory store
    pass

def login_user(username, password):
    # Logic for logging in a user
    user = find_user_by_username(username)
    if user and check_password(password, user["password"]):
        return generate_token(user["id"], user["password"])
    return None

def reset_password(username, old_password, new_password):
    # Logic for resetting a user's password
    user = find_user_by_username(username)
    if user and check_password(old_password, user["password"]):
        user["password"] = hash_password(new_password)
        return True
    return False
