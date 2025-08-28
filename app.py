from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from models.user_models import UserLogin, UserRegister
from fastapi import Depends, FastAPI, HTTPException
from authenticator.utils import check_password, find_user_by_username, hash_password, save_user_details, validate_input
from authenticator.token_service import generate_token
from vehicle.vehicle_api import router as vehicle_router

app = FastAPI(title="Vehicle detail API", version="1.0.0")
app.include_router(vehicle_router, tags=["Vehicle"])

authenticate_user = HTTPBearer()

# --------- Auth Endpoints ---------
@app.get("/")
def root():
    return {"message": "Welcome to the API! Go to /docs for Swagger UI"}

@app.post("/register")
def register_user(user: UserRegister):
    # Registration logic here
    existing_user = find_user_by_username(user.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    user.password = hash_password(user.password)
    inserted_id = save_user_details(user)
    if not inserted_id:
        raise HTTPException(status_code=500, detail="User registration failed")
    print(f"User registered successfully: {inserted_id} {user.username}, {user.password}")

    return {"message": "User registered successfully"}

@app.post("/login")
def login_user(user: UserLogin):
    # Login logic here
    db_user = find_user_by_username(user.username)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found, please register first.")
    
    if not check_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = generate_token(db_user["_id"], db_user["password"])
    return {"message": "User logged in successfully", "token": token}
