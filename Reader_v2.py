import pandas as pd
import mysql.connector as sql
from sqlalchemy import create_engine
import streamlit as st

#Funktion die den Tunnel zur Datenbank aufbaut
class Reader_2:
    def __init__(self):
        self.config = {
                'host': "localhost",
                'user': "DEIN_DATENBANK_USER",
                'password': "DEIN_DATENBANK_PASSWORT",
                'database': "Dashboard-Projekt"
        }
        #-> self.config, nutzen wir später um smartere Erstellung der Leitung zu erzeugen 

        #Connection-String (die Adresse) bauen
        # Wichtig: mysql+mysqlconnector sagt Python, welchen Treiber er nutzen soll
        self.url = f"mysql+mysqlconnector://{self.config['user']}:{self.config['password']}@{self.config['host']}/{self.config['database']}"
        
        #Engine
        self.engine = create_engine(self.url)

    def build_channel(self, query):
        """Öffnet die Leitung, holt Daten und schließt sie automatisch."""
        print("Verbindung wird aufgebaut (SQLAlchemy)...")
        
        with self.engine.connect() as conn:
            df = pd.read_sql(query, conn)
        return df

    def sales(self):
        query = """
            SELECT 
                Date(oo.order_purchase_timestamp) AS Tag,
                SUM(oop.payment_value) as Umsatz
            FROM olist_orders oo
            LEFT JOIN olist_order_payments oop ON oo.order_id = oop.order_id
            WHERE oo.order_status NOT IN ('canceled', 'unavailable')
            GROUP BY Tag
            ORDER BY Tag
            """
        df = self.build_channel(query)
        df["Umsatz"] = round(df["Umsatz"], 2) #-> damit wir mit den Daten rechnen können, z.B. summieren, Durchschnitt berechnen, etc.
        return df
    
    def top_seller(self):
        query = """
                SELECT
                    ooi.seller_id,
                    SUM(ooi.price) as Gesamtumsatz,
                    COUNT(ooi.order_id) as Anzahl_Verkaeufe
                FROM olist_sellers os JOIN olist_order_items ooi ON os.seller_id = ooi.seller_id
                GROUP BY  ooi.seller_id
                ORDER BY Anzahl_Verkaeufe DESC
                LIMIT 10
                """
        df = self.build_channel(query)
        return df
    
    def geolocationen(self):
        query = """
                SELECT 
                geolocation_zip_code_prefix, AVG(geolocation_lat)  LAT, AVG(geolocation_lng) LNG
                FROM olist_geolocation
                GROUP BY geolocation_zip_code_prefix
                """
        df = self.build_channel(query)
        return df
    
    def top_city(self):
        query = """
                SELECT customer_city, COUNT(customer_city) AS TOP_City
                FROM olist_customer
                GROUP BY customer_city
                ORDER BY TOP_City DESC
                LIMIT 10
                """
        df = self.build_channel(query)
        return df

    def delivery_delay_per_month(self):
        #->DATE_FORMAT machen wir damit wir nach Monat gruppieren und sortieren können
        #->DATEDIFF wird genutzt um subtrahieren zwischen Datum zu machen
        query = """
                SELECT 
                DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS Monat,  
                AVG(DATEDIFF(order_estimated_delivery_date, order_delivered_customer_date)) AS Lieferabweichung
                FROM olist_orders 
                WHERE order_delivered_customer_date IS NOT NULL 
                AND order_estimated_delivery_date IS NOT NULL
                GROUP BY Monat
                HAVING Lieferabweichung > 0
                ORDER BY Monat
                """
        df = self.build_channel(query)
        return df
    
    def most_popular_product_with_more_than_30_sales(self):
        query = """
                SELECT * FROM dashboard_top_kategorien
                """
        df = self.build_channel(query)
        return df

    def cancellation_quote(self):
        query = """
                SELECT
                (SUM(CASE WHEN order_status = 'canceled' THEN 1 ELSE 0 END)*100)/COUNT(*) AS Storno_Quote
                FROM olist_orders
                """
        df = self.build_channel(query)
        return round(df.iloc[0,0],2)
    
    def unavailable_quote(self):
        query = """
                SELECT
                (SUM(CASE WHEN order_status = 'unavailable' THEN 1 ELSE 0 END) *100.0)/COUNT(*) AS Unavailable_Quote
                FROM olist_orders
                """
        df = self.build_channel(query)
        return round(df.iloc[0,0],2)
    
    def feedback_quote(self):
        query = """
                SELECT (SUM(CASE WHEN review_comment_message IS NOT NULL THEN 1 ELSE 0 END) *100.0)/ COUNT(*) AS Feedback_Quote
                FROM olist_order_reviews
                """
        df = self.build_channel(query)
        return round(df.iloc[0,0],2)
    
    def average_order_value(self):
        query = """
                SELECT SUM(payment_value)/COUNT(DISTINCT order_id) AS Durchschnittlicher_Bestellwert
                FROM olist_order_payments 
                """
        df = self.build_channel(query)
        return round(df.iloc[0,0], 2)
    
    def average_order_items(self):
        query = """
                SELECT AVG(artikel_pro_bestellung) AS Durchschnittlicher_Bestellartikel
                FROM (SELECT COUNT(product_id) As artikel_pro_bestellung FROM olist_order_items GROUP BY order_id) AS subquery
                """
        df = self.build_channel(query)
        return round(df.iloc[0,0],2)
    
    def average_count_order_per_month(self):
        query = """
                SELECT AVG(monatliche_bestellungen) as Duchschnittliche_Anzahl_Bestellungen_Pro_Monat
                FROM (SELECT COUNT(order_id) AS monatliche_bestellungen
                      FROM olist_orders
                      WHERE order_status NOT IN ('canceled', 'unavailable')
                      GROUP BY DATE_FORMAT(order_purchase_timestamp, '%Y-%m')) AS subquery
                """
        df = self.build_channel(query)
        return round(df.iloc[0,0], 1)
    
    def total_sales(self):
        query = """
            SELECT 
                SUM(oop.payment_value) as Gesamtumsatz
            FROM olist_orders oo
            LEFT JOIN olist_order_payments oop ON oo.order_id = oop.order_id
            WHERE oo.order_status NOT IN ('canceled', 'unavailable')
            """
        df = self.build_channel(query)
        return df.iloc[0,0]
    
    def top_city_seller(self):
        query = """
                SELECT seller_city AS TOP_City_Seller
                FROM olist_sellers
                GROUP BY seller_city
                ORDER BY COUNT(seller_city) DESC
                LIMIT 1
                """
        df = self.build_channel(query)
        return df.iloc[0,0]
    
    def top_city_customer(self):
        query = """
                SELECT customer_city AS TOP_City_Kunde
                FROM olist_customer
                GROUP BY customer_city
                ORDER BY COUNT(customer_city) DESC
                LIMIT 1
                """
        df = self.build_channel(query)
        return df.iloc[0,0]
    
    def count_supplied_city(self):
        query = """
                SELECT COUNT(DISTINCT customer_state) AS Anzahl_belieferter_Staaten
                FROM olist_customer
                """
        df = self.build_channel(query)
        return df.iloc[0,0]
    
    def seller_customer_quote(self):
        query = """ 
                SELECT (SUM(CASE WHEN oc.customer_state = os.seller_state THEN 1 ELSE 0 END) * 100.0/COUNT(oo.order_id)) AS Seller_Kunde_Gleicher_Staat
                FROM olist_orders oo JOIN olist_customer oc ON oo.customer_id = oc.customer_id
                JOIN olist_order_items ooi ON ooi.order_id = oo.order_id 
                JOIN olist_sellers os ON ooi.seller_id = os.seller_id
                WHERE oo.order_status NOT IN ('canceled', 'unavailable')
                """
        df = self.build_channel(query)
        return round(df.iloc[0,0], 2)
        
    def repurchase_rate(self):
        query = """
            SELECT 
                (SUM(CASE WHEN anzahl_bestellungen >= 2 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)) AS Wiederkauf_Rate
            FROM (
                SELECT 
                    customer_unique_id, 
                    COUNT(customer_id) AS anzahl_bestellungen
                FROM olist_customer
                GROUP BY customer_unique_id
            ) AS subquery
        """
        df = self.build_channel(query)
        return round(float(df.iloc[0,0]), 2)

    def total_review_score(self):
        query = """
                SELECT AVG(review_score) AS Durchschnittlicher_Review_Score
                FROM olist_order_reviews
                """
        df = self.build_channel(query)
        return round(df.iloc[0,0], 2)
    
    def punctuality_quote(self):
        query = """
                SELECT SUM(CASE WHEN DATEDIFF(order_estimated_delivery_date, order_delivered_customer_date) >= 0 THEN 1 ELSE 0 END)* 100.0 / COUNT(*) AS Puenktlichkeits_Quote
                FROM olist_orders
                WHERE order_delivered_customer_date IS NOT NULL"""
        df = self.build_channel(query)
        return round(df.iloc[0,0], 2)   

    def average_processing_time(self):
        query = """
                SELECT AVG(DATEDIFF(order_delivered_carrier_date,order_approved_at)) AS Durchschnittliche_Bearbeitungszeit
                FROM olist_orders 
                WHERE order_status NOT IN ('canceled', 'unavailable')
                AND order_approved_at IS NOT NULL"""
        df = self.build_channel(query)
        return round(df.iloc[0,0], 2)


    def timeseries_order_products(self):
        query = """
                SELECT
                Date(oo.order_purchase_timestamp) AS Tag,
                COUNT(oo.order_id) AS Anzahl_Bestellungen
                FROM olist_orders oo
                WHERE oo.order_status NOT IN ('canceled', 'unavailable')
                GROUP BY Tag
                ORDER BY Tag
                """
        df = self.build_channel(query)
        return df
    
    def freight_costs(self):
        query = """
                SELECT 
                Date(oo.order_purchase_timestamp) AS Tag,
                SUM(ooi.freight_value) AS Frachtkosten
                FROM olist_order_items ooi JOIN olist_orders oo ON (ooi.order_id = oo.order_id)
                WHERE oo.order_status != "unavailable" AND NOT (oo.order_status = 'canceled' AND oo.order_delivered_carrier_date IS NULL)
                GROUP BY Tag
                ORDER BY Tag
                """
        df = self.build_channel(query)
        return df














