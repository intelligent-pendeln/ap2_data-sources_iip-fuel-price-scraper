from influxdb_client import Point, InfluxDBClient, WriteOptions

from fuel_price import FuelPrice, FuelStation, Fuel

class IIPInfluxDBClientConfig:
    def __init__(self, url: str, token: str, org: str, bucket: str):
        self.url = url
        self.token = token
        self.org = org
        self.bucket = bucket
        
        
class FuelDB:

    def __init__(self, config: IIPInfluxDBClientConfig):
        self.config = config
        self.measurement = "fuel_prices"
        
        self.client = None
        self.read = None
        self.write = None
        
    def connect(self):
        """
        Stellt eine Verbindung zur InfluxDB her.
        """
        self.client = InfluxDBClient(
            url=self.config.url,
            token=self.config.token,
            org=self.config.org
        )
        self.write = self.client.write_api(write_options=WriteOptions(batch_size=1))
        self.read = self.client.query_api()
    

    def save_fuel_price(self, fuel_price: FuelPrice) -> None:
        """
        Speichert den Kraftstoffpreis in der Datenbank.

        Args:
            fuel_price (FuelPrice): Der Kraftstoffpreis, der gespeichert werden soll.
        """

        point = Point(self.measurement)\
            .tag("station_id", fuel_price.station.id)\
            .tag("fuel_name", fuel_price.fuel.fuel_name)\
            .field("price_per_liter", fuel_price.price_per_liter)\
            .time(fuel_price.timestamp)

        self.write.write(
            bucket=self.config.bucket,
            record=point
        )
        print(
            f"Gespeichert: {fuel_price.fuel.fuel_name}: {fuel_price.price_per_liter}")
        
    
    def save_fuel_prices(self, fuel_prices: list[FuelPrice]) -> None:
        """
        Speichert eine Liste von Kraftstoffpreisen in der Datenbank.

        Args:
            fuel_prices (list[FuelPrice]): Eine Liste von Kraftstoffpreisen, die gespeichert werden sollen.
        """

        points = []
        for fuel_price in fuel_prices:
            point = Point(self.measurement)\
                .tag("station_id", fuel_price.station.id)\
                .tag("fuel_name", fuel_price.fuel.fuel_name)\
                .field("price_per_liter", fuel_price.price_per_liter)\
                .time(fuel_price.timestamp)
            points.append(point)
        self.write.write(
            bucket=self.config.bucket,
            record=points
        )
        
        print(f"Gespeichert: {len(fuel_prices)} Kraftstoffpreise")
    

    def get_latest_fuel_price(self, station: FuelStation, fuel: Fuel) -> FuelPrice:
        """
        Holt den neuesten Kraftstoffpreis für einen bestimmten Kraftstofftyp an einer Tankstelle.

        Args:
            station_id (str): Die ID der Tankstelle.
            fuel (Fuel): Der Kraftstofftyp.

        Returns:
            FuelPrice: Der neueste Kraftstoffpreis.
        """

        query = f"""
            from(bucket: "{self.config.bucket}")
            |> range(start: -1h)
            |> filter(fn: (r) => r["_measurement"] == "{self.measurement}")
            |> filter(fn: (r) => r["station_id"] == "{station.id}")
            |> filter(fn: (r) => r["fuel_name"] == "{fuel.fuel_name}")
            |> last()
        """

        result = self.read.query(query)
        if result:
            table = result[0]
            if table.records:
                record = table.records[0]
                fuel_price = FuelPrice(
                    fuel=fuel.fuel_name,
                    timestamp=record.get_time(),
                    station=station,
                    price_per_liter=record.get_value()
                )
                return fuel_price

        return None

    def get_latest_fuel_prices(self, station: FuelStation) -> list[FuelPrice]:
        """
        Holt die neuesten Kraftstoffpreise für alle Kraftstofftypen an einer Tankstelle.

        Args:
            station_id (str): Die ID der Tankstelle.

        Returns:
            list[FuelPrice]: Eine Liste von Kraftstoffpreisen.
        """

        query = f"""
            from(bucket: "{self.config.bucket}")
            |> range(start: -1d)
            |> filter(fn: (r) => r["_measurement"] == "{self.measurement}")
            |> filter(fn: (r) => r["station_id"] == "{station.id}")
            |> aggregateWindow(every: 1d, fn: last, createEmpty: false)
        """

        result = self.read.query(query)
        fuel_prices = []

        if result:
            for table in result:
                reconds = table.records
                if reconds:
                    record = reconds[-1]
                    fuel_price = FuelPrice(
                        fuel=station.get_fuel_by_name(record["fuel_name"]),
                        timestamp=record.get_time(),
                        station=station,
                        price_per_liter=record.get_value()
                    )
                    fuel_prices.append(fuel_price)

        return fuel_prices
    
    def close(self):
        """
        Schließt die Verbindung zur InfluxDB.
        """
        if self.client:
            self.client.close()