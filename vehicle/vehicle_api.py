from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from authenticator.token_service import validate_token
from vehicle.feature_type import clean_value
from vehicle import makeModelYear
from db.connectionDB import MongoDBConnection
from models.vehicle_models import VehicleOption, VehicleRequest
from vehicle import vehicle_search


router = APIRouter()
auth_scheme = HTTPBearer()

# ----- Dependency to validate token -----
def get_current_user(token: HTTPAuthorizationCredentials = Depends(auth_scheme)):
    from authenticator.token_service import validate_token
    user_data = validate_token(token.credentials)
    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user_data

# View Vehicles
@router.get("/vehicle/view")
def view_vehicles(user = Depends(auth_scheme)):
    try:
            mongo_conn = MongoDBConnection()
            collection = mongo_conn.get_collection("pages")
            documents = collection.find({}, {})
            result = [
                {
                    "id": str(doc["_id"]),
                    "make": doc.get("make", ""),
                    "model": doc.get("model", ""),
                    "url": doc.get("url", "")
                }
                for doc in documents
            ]
    except Exception as e:
            print(f"Error occurred while fetching from database: {e}")
    finally:
            if mongo_conn:
                mongo_conn.close_connection()
    return {"message": "Vehicle viewed successfully", "data": result}


# ----- Add Vehicle -----
@router.post("/vehicle/add")
def add_vehicle(vehicle: VehicleRequest, user=Depends(get_current_user)):
    try:
        mongo_conn = MongoDBConnection()
        existing_vehicle = mongo_conn.get_vehicle(vehicle.make, vehicle.model)
        if existing_vehicle:
            existing_vehicle["_id"] = str(existing_vehicle["_id"])
            return {"status_code": 200, "detail": "Vehicle already exists", "ID": existing_vehicle["_id"]}

        try:
            vehicleMakeModelYear = makeModelYear.MakeModelYear(vehicle.make, vehicle.model)
            url = vehicleMakeModelYear.getCompanyUrl()
            vehicle_scraper = vehicle_search.VehicleScraper(vehicle.make, vehicle.model, url)
            vehicleData = vehicle_scraper.fetch_vehicle_webdata()

            if not vehicleData:
                raise HTTPException(status_code=404, detail="No vehicle data found")

            # Save to DB
            mongo_conn.saveWebPage(url, vehicleData, vehicle.make, vehicle.model)
            mongo_conn.close_connection()
    
        except Exception as e:
            print(f"Error occurred: {e}")
            return
    except Exception as e:
        print(f"Error occurred while adding vehicle: {e}")
    finally:
        if mongo_conn:
            mongo_conn.close_connection()
    return {"message": "Vehicle added successfully"}

# ---- Search Vehicle Options----
@router.post("/vehicle/search")
def search_vehicle_options(vehicle: VehicleOption, user=Depends(get_current_user)):
    try:
        mongo_conn = MongoDBConnection()
        result = mongo_conn.get_vehicle(vehicle.make, vehicle.model)
        if not result:
            raise HTTPException(status_code=404, detail="Vehicle not found")

        option = VehicleOption(
            make=vehicle.make,
            model=vehicle.model,
            engine=clean_value(result, "engine"),
            fuel=clean_value(result, "fuel"),
            sunroof=clean_value(result, "sunroof"),
            co2=clean_value(result, "co2")
        )
        return {"message": "Vehicle found", "data": option}

        vehicle.engine = clean_value(vehicleData, "engine")
        vehicle.fuel = clean_value(vehicleData, "fuel")
        vehicle.sunroof = clean_value(vehicleData, "sunroof")
        vehicle.co2 = clean_value(vehicleData, "co2")
    except Exception as e:
        print(f"Error occurred while searching vehicle: {e}")
    finally:
        if mongo_conn:
            mongo_conn.close_connection()