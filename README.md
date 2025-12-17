# IIP Fuel Price Scraper

## Übersicht

Ein kleines Skript, dass aktuelle Benzinpreise von Tankstellen abruft und sie in einer Datenbank speichert. Sie dienen als Referenzwerte für die Verbrauchswerte und Kosten der berechneten Routen des IIP Routing Moduls [(siehe Repo)](https://gitlab.hs-osnabrueck.de/iip/iip-routing-modul).

Aktuell wird die Q1 Tankstelle in Osnabrück eingesetzt, die Datenbank könnte aber um weitere Tankstellen ergänzt werden. Geparsed wird von dieser Infoseite: https://www.q1.eu/de/tankstellen/osnabrueck-kurt-schumacher-damm-q1-tankstelle

Geparsed wird mit Selenium, als Datenbank kommt die IIP-Influx-Instanz zum Einsatz.

## Konfiguration

Die Tankstellendaten und URLs befinden sich in [default_station.py](default_station.py). 
Der Parser ist allerdings fix auf diese Art der HTML-Darstellung der Preise angepasst.
Bei anderweitigen Tankstellen, die angefragt werden sollen müsste dann dementsprechend die Methode `read_fuel_prices(station: FuelStation)` angepasst werden. Diese befindet sich in [`fuel_parser.py`](fuel_parser.py).