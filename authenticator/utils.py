# Functions:
# - hash_password()
# - check_password()
# import json
import bcrypt
from db.connectionDB import MongoDBConnection

def hash_password(password):
    # Logic for hashing a password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed

def check_password(password, hashed_password):
    # Logic for checking a password
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password)

def find_user_by_username(username):
    # Logic for finding a user by username
    try:
        mongo_conn = MongoDBConnection()
    except Exception as e:
        print(f"Error creating MongoDB connection: {e}")
        return None
    
    try:
        user = mongo_conn.get_user(username)
        if not user:
            raise ValueError("User not found")
    except Exception as e:
        return None
    finally:
        mongo_conn.close_connection()
    return user

def validate_input(prompt):
    # Logic for validating user input
    while True:
        user_input = input(prompt)
        if user_input.strip() == "":
            print("Input cannot be empty.")
            continue
        if not isinstance(user_input, str):
            print(f"Input must be of type {str.__name__}.")
            continue
        return user_input

def save_user_details(user_data):
    # Logic for saving user data
    try:
        mongo_conn = MongoDBConnection()
        return mongo_conn.saveUser(user_data)
    except Exception as e:
        print(f"Error saving user: {e}")
    
    finally:
        mongo_conn.close_connection()