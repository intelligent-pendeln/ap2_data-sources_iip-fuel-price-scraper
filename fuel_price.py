from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

# TODO: Needs shared model repo
class Coordinate(BaseModel):
    lat: float = Field(default=0.0, title="Latitude", description="Die Latitude des Koordinatenpunktes", le=90, ge=-90) 
    lon: float = Field(default=0.0, title="Longitude", description="Die Longitude des Koordinatenpunktes", le=180, ge=-180)


class FuelType(str, Enum):
    PETROL_90 = "PETROL_90"  # E10
    PETROL_95 = "PETROL_95"  # E5 / Super
    PETROL_98 = "PETROL_98"  # Super Plus
    DIESEL = "DIESEL"


class Fuel(BaseModel):
    fuel_name: str
    fuel_type: FuelType


class FuelStation(BaseModel):
    id: str
    url: str
    location: Coordinate
    name: str    
    fuels : list[Fuel]
    
    def get_fuel_by_name(self, fuel_name: str) -> Fuel | None:
        """
        Get fuel by name.
        """
        for fuel in self.fuels:
            if fuel.fuel_name == fuel_name:
                return fuel
        return None
    
    def get_fuels_by_type(self, fuel_type: FuelType) -> list[Fuel]:
        """
        Get fuels by type.
        """
        return [fuel for fuel in self.fuels if fuel.fuel_type == fuel_type]


class FuelPrice(BaseModel):
    fuel: Fuel
    timestamp: datetime
    station: FuelStation
    price_per_liter: float
