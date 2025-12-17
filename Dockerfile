FROM selenium/standalone-chrome:latest

# Setze Umgebungsvariablen für bessere Performance
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Wechsle zu Root für Installation, dann zurück zu seluser für Sicherheit
USER root
WORKDIR /home/fuel

# Installiere Python-Pakete mit besserem Caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Kopiere Application Code
COPY . .

# Erstelle logs Verzeichnis falls es nicht existiert
RUN mkdir -p logs && chown -R seluser:seluser /home/fuel

# Wechsle zurück zum seluser für Sicherheit
USER seluser

CMD ["python", "fuel_parser.py"]
