from enum import Enum, auto
import re

class FeatureType(Enum):
    POWER = auto()
    ENGINE = auto()
    FUEL = auto()
    CO2 = auto()
    SUNROOF = auto()

class PowerOption(Enum):
    DIESEL_ENGINE = "Diesel Engine"
    CHARGING_CAPACITY = "Charging Capacity"
    SYSTEM_OUTPUT = "System Output"
    COMBUSTION_ENGINE = "Combustion Engine"
    ELECTRIC_MOTOR = "Electric Motor"
    OTHER = "Other"

class EngineOption(Enum):
    PETROL = "Petrol"
    DIESEL = "Diesel"
    PLUG_IN_HYBRID = "Plug-in Hybrid"
    HYBRID = "Hybrid"
    ELECTRIC = "Electric"

class FuelOption(Enum):
    MPG = "Miles per gallon"

class CO2Option(Enum):
    GRAMS_PER_KM = "g/km"

class SunroofOption(Enum):
    PANORAMIC = "Panoramic"
    GLASS = "Glass"
    SUNROOF = "Sunroof"
