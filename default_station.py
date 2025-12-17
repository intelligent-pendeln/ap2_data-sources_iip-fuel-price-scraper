from fuel_price import Coordinate, Fuel, FuelStation, FuelType

default_station = FuelStation(
    id="q1_osnabrueck",
    url="https://www.q1.eu/de/tankstellen/osnabrueck-kurt-schumacher-damm-q1-tankstelle",
    location=Coordinate(
        lat=52.27092082156239,
        lon=8.026044645326692,
    ),
    name="Q1 Osnabrück",
    fuels=[
        Fuel(
            fuel_name="Super E10",
            fuel_type=FuelType.PETROL_90,
        ),
        Fuel(
            fuel_name="Super",
            fuel_type=FuelType.PETROL_95,
        ),
        Fuel(
            fuel_name="Diesel HVO100",
            fuel_type=FuelType.DIESEL,
        ),
        Fuel(
            fuel_name="Diesel",
            fuel_type=FuelType.DIESEL,
        ),
    ],
)