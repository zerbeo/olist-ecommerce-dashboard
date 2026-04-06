import streamlit as st
import pandas as pd
from Reader_v2 import Reader_2

class Dashboard_2:

    def __init__(self):
        pass
    
    #Dataframe in das richtige zeitliche Format bringen und danach gruppieren
    def adjust_data(self, df, interval, key_figure):

        interval_dictionary = {"Monat" : "M", "Woche":"W","Quartal":"Q"}

        if "Tag" in df.columns and interval in interval_dictionary:    
            interval_code = interval_dictionary[interval]
            df[interval] = df["Tag"].dt.to_period(interval_code).dt.to_timestamp()       
                
            df_grouped = df.groupby(interval).agg({key_figure: "sum"}).reset_index() 

            if interval == "Woche":
                df = df_grouped.iloc[:-3] #da die letzten 3 Wochen unvollständig sind, nehmen wir diese raus
            if interval == "Monat" or interval == "Quartal": 
                df = df_grouped.iloc[:-1] #da der letzte Monat/Quartal unvollständig ist, nehmen wir diese raus

        if "Monat" in df.columns and interval == "Monat":
            df[interval] = pd.to_datetime(df["Monat"], format="%Y-%m")  
        
        return df

    #Glättung, damit die Prognose nicht so stark schwankt, sondern eher eine glatte Linie ist
    def smooth(self, df, interval, key_figure):
        if interval == "Woche":
            df[f"{key_figure}_smooth"] = df[key_figure].rolling(window=4, min_periods=1).mean() #window=4, Durchschnitt der letzten 4 Wochen  
        if interval == "Monat":
            df[f"{key_figure}_smooth"] = df[key_figure].rolling(window=3, min_periods=1).mean() #window=3, Durchschnitt der letzten 3 Monate 
        return df
        