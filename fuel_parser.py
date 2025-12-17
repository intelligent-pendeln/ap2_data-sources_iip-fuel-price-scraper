from datetime import datetime, timezone
import time
from dotenv import load_dotenv
import os

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from zoneinfo import ZoneInfo
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

from fuel_db import FuelDB, IIPInfluxDBClientConfig
from fuel_price import FuelPrice, FuelStation
from default_station import default_station


fuel_db: FuelDB = None

def connect_to_fuel_db():
    global fuel_db
    
    fuel_db = FuelDB(IIPInfluxDBClientConfig(
        url=os.getenv("FUEL_DB_URL"),
        token=os.getenv("FUEL_DB_TOKEN"),
        org=os.getenv("FUEL_DB_ORG"),
        bucket=os.getenv("FUEL_DB_BUCKET")
    ))
    
    fuel_db.connect()


def read_fuel_prices(station: FuelStation) -> list[FuelPrice]:
    fuel_prices = []
    
      # Selenium-Konfiguration
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)

    print(f"Lese Preise von {station.name}... unter {station.url}")

    driver.get(station.url)
    time.sleep(2)  # Wartezeit anpassen, damit alle dynamischen Inhalte geladen werden
    # Finde alle Wrapper-Elemente, die die Preise enthalten
    price_wrappers = driver.find_elements(By.CSS_SELECTOR, ".gas-pricetable .price-wrapper")
    for wrapper in price_wrappers:
        try:
            # Fuel-Text auslesen und bereinigen (Zeilenumbrüche entfernen)
            fuel_text = wrapper.find_element(By.CSS_SELECTOR, ".fuel").text
            fuel_text = " ".join(fuel_text.split()).strip()
            
            # Price-Element auslesen und nur den Text des ersten span-Elements verwenden
            price_element = wrapper.find_element(By.CSS_SELECTOR, ".price")
            price_spans = price_element.find_elements(By.TAG_NAME, "span")
            if price_spans:
                price_text = price_spans[0].text
            else:
                price_text = price_element.text

            cleaned_price = price_text.replace(",", ".").replace("€", "").strip()
            try:
                price_value = float(cleaned_price)
            except ValueError:
                price_value = None

            if price_value is not None:
                fuel_price = FuelPrice(
                    fuel=station.get_fuel_by_name(fuel_text),
                    timestamp=datetime.now(timezone.utc).replace(tzinfo=None),#datetime.utcnow(),
                    station=station,
                    price_per_liter=price_value
                )
                fuel_prices.append(fuel_price)
                print(f"Erfasst: {fuel_text}: {price_value}")
            else:
                print(f"Ungültiger Preis für {fuel_text}: {price_text}")
        except Exception as e:
            print("Fehler beim Auslesen eines Elements:", e)
    driver.quit()
    return fuel_prices


def save_fuel_price(fuel_price: FuelPrice) -> None:
    """
    Speichert den Kraftstoffpreis in der Datenbank.

    Args:
        fuel_price (FuelPrice): Der Kraftstoffpreis, der gespeichert werden soll.
    """
    fuel_db.save_fuel_price(fuel_price)
    

def save_fuel_prices(fuel_prices: list[FuelPrice]) -> None:
    """
    Speichert eine Liste von Kraftstoffpreisen in der Datenbank.

    Args:
        fuel_prices (list[FuelPrice]): Eine Liste von Kraftstoffpreisen, die gespeichert werden sollen.
    """
    fuel_db.save_fuel_prices(fuel_prices)
    

def scrape_once():
    timestamp = datetime.now(ZoneInfo("Europe/Berlin")).strftime("%Y-%m-%d %H:%M:%S")
    print(f"----------{timestamp}----------")
    
    try:
        fuel_prices = read_fuel_prices(default_station)
        save_fuel_prices(fuel_prices)
    except Exception as e:
        print(f"Fehler beim Scrapen: {e}")
    
    print("---------------------------------------")


def main():
    load_dotenv()
    connect_to_fuel_db()
    
    interval_minutes = int(os.getenv("SCRAPER_INTERVAL_MINUTES", "15"))
    print(f"Starte Scraper mit einem Intervall von {interval_minutes} Minuten.")
    
    # Einfacher Scheduler mit konfigurierbarem Intervall
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        scrape_once, 
        IntervalTrigger(minutes=interval_minutes), 
        coalesce=True, 
        max_instances=1
    )
    scheduler.start()
    
    try:
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown(wait=False)
        fuel_db.close()
    
if __name__ == "__main__":
    main()