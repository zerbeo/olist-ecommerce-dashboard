import pandas as pd
from Forecast import Forecast
from Reader_v2 import Reader_2
import streamlit as st
import plotly.express as px
from Dashboard_v2 import Dashboard_2
import pydeck as pdk
from Forecast import Forecast

class Viewer:

    def __init__(self):

        self.dashboard = Dashboard_2()
        self.reader = Reader_2()
        self.forecast = Forecast()
        
    def dashboard_creator(self):
        #Title
        st.title("📊 Olist Management Dashboard")
        #Tabs
        t_sales_development, t_geography_distribution, t_marketing, t_logistics, t_forecast = st.tabs(["Umsatzentwicklung", "Geographische Verteilung", "Marketing", "Logistik", "Prognose"])
        #Kacheln
        with t_sales_development:

            st.markdown("#### Umsatzentwicklung über die Zeit 📈")
            #Umsatzkennzahlen
            c1_sales, c2_sales, c3_sales, c4_sales = st.columns(4)

            with c1_sales:
                average_order_value = self.reader.average_order_value()
                st.metric(label="Durchschnittlicher Bestellwert", value=f"${average_order_value}")
            with c2_sales:
                average_order_items = self.reader.average_order_items()
                st.metric(label="Durchschnittliche Artikel pro Bestellung", value=f"{average_order_items}")
            with c3_sales:
                average_count_order_per_month = self.reader.average_count_order_per_month()
                st.metric(label="Durchschnittliche Anzahl Bestellungen pro Monat", value=f"{average_count_order_per_month:.0f}")
            with c4_sales:
                total_sales = self.reader.total_sales()
                st.metric(label="Gesamtumsatz", value=f"${total_sales:,.2f}")

            st.divider()
            #Umsatzdaten holen
            df_sales = self.reader.sales() 
            #in Datetime-Format umwandeln für z.B. gruppieren nach Woche
            df_sales["Tag"] = pd.to_datetime(df_sales["Tag"])  
            #je mehr "#" desto kleiner die Überschrift
            st.markdown("#### Umsatzentwicklung über die Zeit 📈") 
            #Auswahlpoints für den Umsatzplot
            selection = st.radio("Intervall auswählen", options=["Woche", "Monat", "Quartal"], horizontal=True, key="interval")

            df_sales = self.dashboard.adjust_data(df = df_sales, interval = selection, key_figure = "Umsatz")
            #Umsatzgraphik
            sales_fig = px.area( 
                data_frame=df_sales,
                x = selection,
                y = "Umsatz",
                labels={selection : f"Zeitraum ({selection})", "Umsatz":"Umsatz in $"},
                title = f"{selection} Gesamtumsatz",
                markers=True,
                template="plotly_dark"
                )
            #x-Achse dynamisch anpassen
            update_xaxes = {"Monat":"%Y-%m", "Woche":"%Y-%W", "Quartal":"%Y-Q%q"} 
            #x-Achse dynamisch anpassen
            sales_fig.update_xaxes(tickformat=update_xaxes[selection]) 
            #Hovertemplate anpassen
            sales_fig.update_traces(hovertemplate="<b>%{data.name}</b><br>Zeitraum: %{x}<br>Umsatz: $%{y:,.2f}") 
            #Graphik anzeigen
            st.plotly_chart(sales_fig, use_container_width=True) 
            st.divider()

        with t_geography_distribution:    

            st.markdown("#### Geographische Verteilung der Kunden 🗺️")

            c1_geography, c2_geography, c3_geography, c4_geography = st.columns(4)
            #Geographische Kennzahlen
            with c1_geography:
                top_city_seller = self.reader.top_city_seller()
                st.metric(label="Stadt mit den meisten Verkäufern", value=top_city_seller)
            with c2_geography:
                top_city_customer = self.reader.top_city_customer()
                st.metric(label="Stadt mit den meisten Kunden", value=top_city_customer)
            with c3_geography:
                count_supplied_city = self.reader.count_supplied_city()
                st.metric(label="Anzahl belieferten Städte", value=count_supplied_city)
            with c4_geography:
                seller_customer_quote = self.reader.seller_customer_quote()
                st.metric(label="Prozentualer Anteil lokaler Verkäufer", value=f"{seller_customer_quote}%")
            st.divider()

            c_map, c_top_city = st.columns(2)
    
            with c_map:

                st.markdown("#### Geographische Verteilung der Kunden 🗺️")
                #Geolocationen der Kunden
                df_geo = self.reader.geolocationen()
                #damit es mit Plotly funktioniert, müssen die Spalten "lat" und "lon" heißen
                df_geo = df_geo.rename(columns = {"LAT":"lat", "LNG":"lon"}) 

                #Canvas zum Daten darstellen
                view_state = pdk.ViewState(
                    latitude=-15.0,  #etwas nördlicher als der Durchschnitt Brasiliens
                    longitude=-50.0, #etwas westlicher, um Südamerika zu zentrieren
                    zoom=3,         #kleinerer Zoom = größeres Sichtfeld (Südamerika)
                    pitch=30 #Neigung der Karte, damit es 3D aussieht
                )

                #Daten, die auf der Karte darstell werden
                layer = pdk.Layer(
                    "HeatmapLayer", #Art der Darstellung
                    data = df_geo,
                    get_position = ["lon","lat"], #Position aus den Spalten "lon" und "lat" 
                    padiusPixels=1
                )

                deck = pdk.Deck(
                    map_style = "dark", #Stil der Karte
                    initial_view_state = view_state,
                    layers = [layer],
                    tooltip={"text": "PLZ Prefix: {geolocation_zip_code_prefix}"}
                )
                st.pydeck_chart(deck)

            with c_top_city:

                st.markdown("#### Geographische Verteilung 🗺️")
                #Top 10 Städte mit meisten Bestellungen
                top_city = self.reader.top_city().rename(columns={"customer_city": "Stadt", "TOP_City": "Anzahl Bestellungen"})
                #Top Städte Tabelle anzeigen lassen
                st.dataframe(top_city, hide_index = True) 
            st.divider()

        with t_marketing:

            st.markdown("#### Marketing-Kennzahlen 📈")

            c1_marketing, c2_marketing, c3_marketing = st.columns(3)
            #Marketing Kennzahlen
            with c1_marketing:
                feedback_quote = self.reader.feedback_quote()
                st.metric(label="Feedback-Quote", value=f"{feedback_quote}%")
            with c2_marketing:
                repurchase_rate = self.reader.repurchase_rate()
                st.metric(label="Wiederkauf-Rate", value=f"{repurchase_rate}%")
            with c3_marketing:
                total_review_score = self.reader.total_review_score()
                st.metric(label="Durchschnittlicher Review-Score", value=f"{total_review_score}")
            st.divider()

            c_top_seller, c_most_popular_product = st.columns(2) 
        
            with c_top_seller:
                st.markdown("#### Top 10 Verkäufer 🏆")
                top_seller = self.reader.top_seller().rename(columns={"seller_id": "Verkäufter ID", "Gesamtumsatz": "Gesamtumsatz in $", "Anzahl_Verkaeufe": "Anzahl Verkäufe"})
                st.dataframe(top_seller, hide_index = True)

            with c_most_popular_product:
                st.markdown("#### Beliebteste Produktkategorien mit mehr als 30 Käufen 🛒")
                #Übersetzer der Produkte
                top_product = self.reader.most_popular_product_with_more_than_30_sales().rename(columns={"product_id": "Produkt ID", "Anzahl_Verkaeufe": "Anzahl Verkäufe", "Average_Score": "Durchschnittsbewertung"})
                product_translator = {"cama_mesa_banho":"Bett, Tisch & Bad","beleza_saude":"Beauty & Gesundheit","esporte_lazer":"Sport & Freizeit","moveis_decoracao":"Möbel & Dekoration",
                                       "informatica_acessorios": "Computer & Zubehör", "utilidades_domesticas":"Haushaltswaren","relogios_presentes":"Uhren & Geschenke",
                                       "telefonia":"Smartphones & Telefonie","construcao_ferramentas_construcao": "Baumarkt & Garten", "automotivo":"Auto & Zubehör","livros_interesse_geral": "Bücher (Allgemein)",
                                        "construcao_ferramentas_ferramentas": "Werkzeuge & Bau","flores": "Blumen","livros_importados": "Importierte Bücher",
                                        "livros_tecnicos": "Fachbücher","alimentos_bebidas": "Lebensmittel & Getränke","malas_acessorios": "Koffer & Taschen",
                                        "portateis_casa_forno_e_cafe": "Haushaltsgeräte (Kaffee & Ofen)","fashion_esporte": "Sportbekleidung","fashion_calcados": "Schuhe"}
                top_product["Kategorie"] = top_product["Kategorie"].replace(product_translator)
                st.dataframe(top_product, hide_index = True)
            st.divider()

        with t_logistics:
            
            st.markdown("#### Logistik-Kennzahlen 🚚")
    
            #Logistik Kennzahlen
            c1_logistics, c2_logistics, c3_logistics, c4_logistics = st.columns(4) 

            with c1_logistics : 
                cancellation_quote = self.reader.cancellation_quote()
                st.metric(label ="Storno-Quote", value = f"{cancellation_quote}%") 
            with c2_logistics:
                unavailable_quote = self.reader.unavailable_quote()
                st.metric(label ="Unavailable-Quote", value = f"{unavailable_quote}%")  
            with c3_logistics:
                punctuality_quote = self.reader.punctuality_quote()
                st.metric(label="Pünktlichkeits-Quote", value=f"{punctuality_quote}%")
            with c4_logistics:
                average_processing_time = self.reader.average_processing_time()
                st.metric(label="Durchschnittliche Bearbeitungszeit", value=f"{average_processing_time} Tage")
            st.divider()

            st.markdown("#### Durchschnittliche Lieferverzögerung pro Monat 🚚")
            #Lieferverzögerungsdaten pro Monat
            delivery_delay = self.reader.delivery_delay_per_month() 
            delivery_delay["Monat"] = pd.to_datetime(delivery_delay["Monat"]) 

            delivery_delay_fig = px.bar(
                data_frame=delivery_delay,
                x = delivery_delay.columns[0],
                y = delivery_delay.columns[1], 
                labels={delivery_delay.columns[0]: "Monat", delivery_delay.columns[1]: "Durchschnittliche Lieferverzögerung in Tagen"},
                title = "Durchschnittliche Lieferverzögerung pro Monat",
                template="plotly_dark"
            )   
            delivery_delay_fig.update_xaxes(tickformat="%Y-%m") 

            st.plotly_chart(delivery_delay_fig, use_container_width=True)
            st.divider()

        with t_forecast:

            st.markdown("#### Umsatzprognose für die Zukunft 🔮")

            c1_prognose, c2_prognose, c3_puffer = st.columns(3)

            with c1_prognose:
                #Intervall auswählen 
                forecast_interval = st.radio("Intervall für die Prognose auswählen", options=["Woche", "Monat"], horizontal=True, key="prognose_intervall") 
            with c2_prognose:
                #Historische- und Prognosedaten gemeinsam einblenden
                show_history_sales = st.radio("Bisherige Umsatzentwicklung einblenden?", options=["Ja", "Nein"], horizontal=True, key="bisheriger_umsatz") 

            interval_mapping = {"Woche":25,"Monat":4}
            future_interval = interval_mapping[forecast_interval]

            #Umsatzrohdaten 
            df_sales = self.reader.sales() 
            df_sales["Tag"] = pd.to_datetime(df_sales["Tag"]) 
            #Prognosedaten erzeugen
            df_sales_forecast = self.forecast.df_create_forecast(df = df_sales.copy(), interval = forecast_interval, future = future_interval, key_figure = "Umsatz") 

            if show_history_sales == "Nein":
                sales_forecast_fig = px.line(
                    data_frame = df_sales_forecast,
                    x = df_sales_forecast.columns[0], #x-Achse die erste Spalte des DataFrame 
                    y = df_sales_forecast.columns[1], # y-Achse die zweite Spalte des DataFrame
                    labels={df_sales_forecast.columns[0]: "Zukünftiger Zeitraum", df_sales_forecast.columns[1]: "Prognostizierter Umsatz in $"},
                    title = f"Umsatzprognose für die nächsten  {future_interval} {forecast_interval}",
                    markers=True,
                    template="plotly_dark"
                )
                if forecast_interval == "Monat":
                    sales_forecast_fig.update_xaxes(
                        tickformat="%Y-%m", 
                        dtick="M2",         #jeden zweiten Monat anzeigen
                        tickangle=0
                    )
                else: #Wochen
                    sales_forecast_fig.update_xaxes(
                        tickformat="%Y-%W", 
                        tickangle=0
                    )
                sales_forecast_fig.update_traces(line_color='#FFA500')


            else: 
            
                df_sales = self.dashboard.adjust_data(df = df_sales, interval= forecast_interval, key_figure="Umsatz") 

                #Spalte für Farbanpassung
                df_sales["Umsatzentwicklung"] = "Historische Daten" 
                df_sales_forecast["Umsatzentwicklung"] = "Prognose" 

                #Lücke zwischen historischen Daten und Prognose schließen
                last_point = df_sales.iloc[[-1]].copy()
                last_point["Umsatzentwicklung"] = "Prognose"
                df_sales_forecast = pd.concat([last_point, df_sales_forecast], ignore_index=True)
                #historische Daten und Prognose zusammenführen
                df_total_sales = pd.concat([df_sales, df_sales_forecast], ignore_index=True)

                sales_forecast_fig = px.line(
                    data_frame = round(df_total_sales, 2),
                    x = df_total_sales.columns[0], 
                    y = df_total_sales.columns[1],
                    labels={df_total_sales.columns[0]: "Zeitraum", df_total_sales.columns[1]: "Umsatz in $"},
                    title = f"Umsatzprognose für die nächsten  {future_interval} {forecast_interval} inkl. bisheriger Entwicklung",
                    markers=True,
                    template="plotly_dark",
                    color = df_total_sales["Umsatzentwicklung"], #Farbeabhängigkeit
                    color_discrete_map={"Historische Daten": '#1f77b4', "Prognose": '#FFA500'} #Farbeeinteilung
                )
                if forecast_interval == "Monat":
                    sales_forecast_fig.update_xaxes(
                        tickformat="%Y-%m", 
                        dtick="M2",         
                        tickangle=0
                    )
                else: #Woche
                    sales_forecast_fig.update_xaxes(
                        tickformat="%Y-%W", 
                        tickangle=0
                    )
                #Legende unter Plot
                sales_forecast_fig.update_layout(legend=dict(orientation="h")) 

            st.plotly_chart(sales_forecast_fig, use_container_width=True)
            st.divider()

            st.markdown("#### Bestellprognose für die Zukunft 🚚")

            show_history_order = st.radio("Bisherige Bestellungen anzeigen?", options = ("Ja", "Nein"),  horizontal = True, key = "Historische Bestelldaten")

            #historische Bestelldaten
            df_count_order = self.reader.timeseries_order_products()
            df_count_order["Tag"] = pd.to_datetime(df_count_order["Tag"])
            #Prognose für Bestellungen für die nächsten 4 Monate
            df_forecast_count_order = self.forecast.df_create_forecast(df = df_count_order, interval = "Monat", future = 4, key_figure = "Anzahl_Bestellungen")

            if show_history_order == "Nein":
                #Prognose plotten
                df_count_order_forecast_fig = px.line(
                    data_frame = df_forecast_count_order,
                    x = df_forecast_count_order.columns[0],
                    y = df_forecast_count_order.columns[1],
                    labels = {df_forecast_count_order.columns[0]: "Zukünftiger Zeitraum", df_forecast_count_order.columns[1]: "Prognostizierte Anzahl Bestellungen"},
                    title = "Prognostizierte Anzahl der Bestellungen für 4 Monate",
                    markers = True,
                    template = "plotly_dark"
                )
                df_count_order_forecast_fig.update_xaxes(
                            tickformat="%Y-%m", 
                            dtick="M1",         
                            tickangle=0
                        )
                st.plotly_chart(df_count_order_forecast_fig)
            
            if show_history_order == "Ja":

                #hsitorische Bestelldaten
                df_count_order_history = self.reader.timeseries_order_products()
                df_count_order_history["Tag"] = pd.to_datetime(df_count_order_history["Tag"]) 
                df_count_order_history = self.dashboard.adjust_data(df = df_count_order_history, interval = "Monat", key_figure = "Anzahl_Bestellungen")

                #Spalte für Farbe
                df_count_order_history["Bestellentwicklung"] = "Historische Daten"
                df_forecast_count_order["Bestellentwicklung"] = "Prognose"

                #Lücke zwischen historischen Daten und Prognose schließen
                last_point = df_count_order_history.iloc[[-1]].copy()
                last_point["Bestellentwicklung"] = "Prognose"
                #historische Daten und Prognose zusammenführen
                df_forecast_count_order = pd.concat([last_point, df_forecast_count_order], ignore_index=True)


                df_count_order_total = pd.concat([df_count_order_history, df_forecast_count_order], ignore_index = True)
                
                df_count_order_total_fig = px.line(
                    data_frame = df_count_order_total,
                    x = df_count_order_history.columns[0],
                    y = df_count_order_history.columns[1],
                    labels = {df_count_order_history.columns[1]: "Anzahl der Bestellungen", df_count_order_history.columns[0]: "Zeitraum"},
                    markers = True,
                    template = "plotly_dark",
                    color = df_count_order_total["Bestellentwicklung"],
                    color_discrete_map={"History": '#1f77b4', "Future": '#FFA500'}
                )
                df_count_order_total_fig.update_xaxes(
                            tickformat="%Y-%m", 
                            dtick="M2",         # "M1" zwingt Plotly zu exakt einem Tick pro Monat
                            tickangle=0
                        )

                df_count_order_total_fig.update_layout(legend=dict(orientation="h"))
                st.plotly_chart(df_count_order_total_fig)

            st.divider()
            st.markdown("#### Frachtkostenprognose für die Zukunft 🚚")

            show_history_freight_cost = st.radio("Bisherige Frachtkosten anzeigen?", options = ("Ja", "Nein"),  horizontal = True, key = "Historische Frachtkosten")
        
            df_freight_cost = self.reader.freight_costs();
            df_freight_cost["Tag"] = pd.to_datetime(df_freight_cost["Tag"])
            df_freight_cost = self.dashboard.adjust_data(df=df_freight_cost,interval="Monat",key_figure="Frachtkosten")
            df_freight_cost_forecast = self.forecast.df_create_forecast(df=df_freight_cost,interval="Monat",future=4,key_figure="Frachtkosten")

            if show_history_freight_cost == "Nein":

                df_freight_cost_forecast_fig = px.line(
                    data_frame = df_freight_cost_forecast,
                    x = df_freight_cost_forecast.columns[0],
                    y = df_freight_cost_forecast.columns[1],
                    labels = {df_freight_cost_forecast.columns[0] : "Zeitraum", df_freight_cost_forecast.columns[1] : "Frachtkosten"},
                    markers = True,
                    template = "plotly_dark"
                )
                df_freight_cost_forecast_fig.update_xaxes(
                            tickformat="%Y-%m", 
                            dtick="M1",         # "M1" zwingt Plotly zu exakt einem Tick pro Monat
                            tickangle=0
                        )
                
                st.plotly_chart(df_freight_cost_forecast_fig)
                
            if show_history_freight_cost == "Ja":

                df_freight_cost = self.reader.freight_costs()
                df_freight_cost["Tag"] = pd.to_datetime(df_freight_cost["Tag"])
                df_freight_cost = self.dashboard.adjust_data(df = df_freight_cost, interval = "Monat", key_figure = "Frachtkosten")

                #Spalte für Farbe 
                df_freight_cost["Frachtkostenarten"] = "Historische Daten"
                df_freight_cost_forecast["Frachtkostenarten"] = "Prognose"
                # Lücke zwischen historischen Daten und Prognose schließen
                last_point = df_freight_cost.iloc[[-1]].copy()
                last_point["Frachtkostenarten"] = "Prognose"    
                df_freight_cost_forecast = pd.concat([last_point, df_freight_cost_forecast], ignore_index=True)
                #historische Daten und Prognose zusammenführen
                df_freight_cost_total = pd.concat([df_freight_cost, df_freight_cost_forecast], ignore_index = True)

                df_freight_cost_total_fig = px.line(
                    data_frame = df_freight_cost_total,
                    x = df_freight_cost_total.columns[0],
                    y = df_freight_cost_total.columns[1],
                    labels = {df_freight_cost_total.columns[0] : "Zeitraum", df_freight_cost_total.columns[1] : "Frachtkosten"},
                    markers = True,
                    template = "plotly_dark",
                    color = df_freight_cost_total["Frachtkostenarten"], 
                    color_discrete_map={"Historische Daten": '#1f77b4', "Prognose": '#FFA500'}
                )
                df_freight_cost_total_fig.update_xaxes(
                            tickformat="%Y-%m", 
                            dtick="M2",      
                            tickangle=0
                        )
                df_freight_cost_total_fig.update_layout(legend=dict(orientation="h"))

                st.plotly_chart(df_freight_cost_total_fig)
                st.divider()



            

        