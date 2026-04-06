import pandas as pd
import mysql.connector as sql

#Rohdaten extrahieren
olist_customer_df = pd.read_csv(r"olist_customers_dataset.csv", sep = ',')
olist_geolocation_df = pd.read_csv(r"olist_geolocation_dataset.csv", sep =',')
olist_order_items_df = pd.read_csv(r"olist_order_items_dataset.csv", sep =',')
olist_order_payments_df = pd.read_csv(r"olist_order_payments_dataset.csv", sep =',')
olist_order_review_df = pd.read_csv(r"olist_order_reviews_dataset.csv", sep =',')
olist_orders_dataset_df = pd.read_csv(r"olist_orders_dataset.csv", sep =',')
olist_products_df = pd.read_csv(r"olist_products_dataset.csv", sep =',')
olist_sellers_df = pd.read_csv(r"olist_sellers_dataset.csv", sep =',')
product_category_name_translation_df = pd.read_csv(r"product_category_name_translation.csv", sep =',')

#Transform Rohdaten vereinheitlichen, bereinigen, gleiche Struktur
#1. die Datumspalten in Dateformate umwandeln-----------------------------------------------------------
#olist_order_items muss angepasst werden
olist_order_items_df['shipping_limit_date'] = pd.to_datetime(olist_order_items_df['shipping_limit_date'])
#olist_order_reviews muss angepasst werden
date_fix_spalten = ['review_creation_date','review_answer_timestamp']
for spalten in date_fix_spalten:
    olist_order_review_df[spalten] = pd.to_datetime(olist_order_review_df[spalten])
#olist_orders_dataset muss angepasst werden
data_fix_spalten2 = ['order_purchase_timestamp','order_approved_at','order_delivered_carrier_date','order_delivered_customer_date','order_estimated_delivery_date']
for spalten2 in data_fix_spalten2:
    olist_orders_dataset_df[spalten2] = pd.to_datetime(olist_orders_dataset_df[spalten2])
#-------------------------------------------------------------------------------------------------------

alle_df = [olist_customer_df,olist_geolocation_df,olist_order_items_df,olist_order_payments_df,olist_order_review_df,olist_orders_dataset_df,olist_products_df,olist_sellers_df,product_category_name_translation_df]

for i in range(len(alle_df)):
    alle_df[i] = alle_df[i].where(pd.notnull(alle_df[i]), None)

#-------------------------------------------------------------------------------------------------------


try: 
#Verbindungsaufbau zur Datenbank
    db = sql.connect(
        host = "localhost", 
        user = "DEIN_DATENBANK_USER",
        password = "DEIN_DATENBANK_PASSWORT",  
        database = "dashboard-projekt"
    )

    cursor = db.cursor(buffered=True)
 
    sql_geolocation = """INSERT INTO olist_geolocation (geolocation_zip_code_prefix,geolocation_lat,geolocation_lng,geolocation_city,geolocation_state) VALUES (%s,%s,%s,%s,%s)"""
    sql_order_items = """INSERT INTO olist_order_items (order_id,order_item_id,product_id,seller_id,shipping_limit_date,price,freight_value) VALUES (%s,%s,%s,%s,%s,%s,%s)"""
    sql_order_payments = """INSERT INTO olist_order_payments (order_id,payment_sequential,payment_type,payment_installments,payment_value) VALUES (%s,%s,%s,%s,%s)"""
    sql_order_reviews = """INSERT INTO olist_order_reviews (review_id,order_id,review_score,review_comment_title,review_comment_message,review_creation_date,review_answer_timestamp) VALUES (%s,%s,%s,%s,%s,%s,%s)"""
    sql_orders_dataset = """INSERT INTO olist_orders (order_id,customer_id,order_status,order_purchase_timestamp,order_approved_at,order_delivered_carrier_date,order_delivered_customer_date,order_estimated_delivery_date)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"""
    sql_products = """INSERT INTO olist_products (product_id,product_category_name,product_name_lenght,product_description_lenght,product_photos_qty,product_weight_g,product_length_cm,product_height_cm,product_width_cm)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    sql_sellers = """INSERT INTO olist_sellers (seller_id,seller_zip_code_prefix,seller_city,seller_state) VALUES (%s,%s,%s,%s)"""
    sql_product_category_name_translation = """INSERT INTO product_category_name_translation (product_category_name,product_category_name_english) VALUES (%s,%s)"""
    sql_customer = """INSERT INTO olist_customer (customer_id,customer_unique_id,customer_zip_code_prefix,customer_city,customer_state)VALUES (%s,%s,%s,%s,%s)"""
    #%s sind Platzhalter für die Spalten

#Daten aus Datenset holen
    daten_customer = olist_customer_df.values.tolist()
    daten_geolocation = olist_geolocation_df.values.tolist()
    daten_order_items = olist_order_items_df.values.tolist()
    daten_order_payments = olist_order_payments_df.values.tolist()
    daten_order_review = olist_order_review_df.values.tolist()
    daten_orders = olist_orders_dataset_df.values.astype(str).tolist()
    daten_products = olist_products_df.values.tolist()
    daten_sellers = olist_sellers_df.values.tolist()
    daten_product_category_name_translation = product_category_name_translation_df.values.tolist()

    liste_sql_upload = [(sql_customer, daten_customer,"Customer"),
                        (sql_geolocation, daten_geolocation,"Geolocation"),
                        (sql_order_items, daten_order_items,"Order_Items"),
                        (sql_order_payments,daten_order_payments,"Order_Payments"),
                        (sql_order_reviews,daten_order_review,"Order_Review"),
                        (sql_orders_dataset,daten_orders,"Orders"),
                        (sql_products,daten_products,"Products"),
                        (sql_sellers,daten_sellers,"Sellers"),
                        (sql_product_category_name_translation, daten_product_category_name_translation,"Product_Category_Name_Translation")
                        ]

    for sql_data, daten_data, name in liste_sql_upload:
        print(f"Starte Upload für: {name}")

        chunk_size = 2000
        for i in range(0,len(daten_data), chunk_size):
        #Damit machen wir aus den Daten kleiner Häppchen
            chunk = daten_data[i : i + chunk_size]
            cursor.executemany(sql_data, chunk)
            db.commit() # Nach jedem Paket speichern
            print(f"-> {i + len(chunk)} von {len(daten_data)} Daten in {name} hochgeladen")

    #Datenbank speichern
        db.commit()

        print(f"Bäm Upload{cursor.rowcount}")

except sql.Error as err:
    print("Fehler beim Upload")
    print(f"SQL sagt {err}")

finally:
    
    if 'cursor' in locals() and cursor:
        cursor.close()
        print("Cursor wurde beendet")
    
    if 'db' in locals() and db.is_connected():
        db.close()
        print("Datenbank wurde geschlossen")
