
from typing import Optional
from pydantic import BaseModel


class VehicleRequest(BaseModel):
    make: str
    model: str
    
class VehicleOption(VehicleRequest):
    engine: Optional[str]
    fuel: Optional[str]
    sunroof: Optional[bool]
    co2: Optional[float]