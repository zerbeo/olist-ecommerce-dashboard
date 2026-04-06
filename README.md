# 📊 Olist E-Commerce Management Dashboard

Eine vollständige Data-Engineering- und Business-Intelligence-Pipeline für das brasilianische E-Commerce-Unternehmen Olist. Dieses Projekt umfasst den gesamten Prozess: von der Datenextraktion (ETL) über das Datenbankdesign bis hin zu einem interaktiven Frontend mit prädiktiver Analytik.

## 🚀 Features
* **ETL-Pipeline:** Automatisierte Bereinigung und Transformation von rohen CSV-Daten in eine relationale Datenbank.
* **SQL-Datenbank:** Performantes Speichern und Abfragen der Daten (inkl. Joins und Aggregationen).
* **Interaktives Frontend:** Streamlit-Dashboard mit mehreren Tabs für Vertrieb, Logistik, Geographie und Marketing.
* **Geodaten-Visualisierung:** 3D-Karten der Kundenverteilung in Brasilien (PyDeck).
* **Prädiktive Analytik:** Zeitreihenprognose (Holt-Winters Exponential Smoothing) zur Vorhersage von zukünftigen Umsätzen und Bestellmengen.

## 🛠️ Tech Stack
* **Sprachen:** Python, SQL
* **Datenbank:** MySQL / MariaDB
* **Data Handling & Model:** Pandas, SQLAlchemy, Statsmodels
* **Frontend & Visualisierung:** Streamlit, Plotly, PyDeck

## 🏗️ Architektur (MVC-Muster)
Das Projekt ist objektorientiert und nach dem Model-View-Controller Prinzip strukturiert:
1. `Connector.py`: ETL-Skript für den Datenbank-Upload.
2. `Reader_v2.py` (Model): Verwaltet die SQL-Verbindungen und Abfragen.
3. `Dashboard_v2.py` (Controller): Datenaufbereitung und Business-Logik (Glättung, Aggregation).
4. `Forecast.py` (Model/Controller): Berechnet Vorhersagen für Zeitreihen.
5. `Viewer_v2.py` (View): Definiert das Layout und die Graphen im Frontend.
6. `Main.py`: Der Einstiegspunkt der Applikation.

## 💻 Lokale Installation

1. **Repository klonen & Abhängigkeiten installieren:**
   ```bash
   pip install -r requirements.txt