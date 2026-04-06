
from statsmodels.tsa.holtwinters import ExponentialSmoothing  # Holt-Winters-Methoden, welche für die Prognose von Zeitreihen verwendet werden können und neuen Daten mehr Gewicht gibt, als älteren Daten. 
import pandas as pd
from Dashboard_v2 import Dashboard_2

class Forecast:
    def __init__(self):
        self.dashboard = Dashboard_2()

    def df_create_forecast(self, df, interval, future, key_figure):
        df = self.dashboard.adjust_data(df, interval,key_figure=key_figure)
        df.sort_values(interval, inplace=True)
        
        df_smooth = self.dashboard.smooth(df = df, interval = interval, key_figure=key_figure) #Glättung der Daten
        smooth_column = f"{key_figure}_smooth"
        model = ExponentialSmoothing(df_smooth[smooth_column], trend="add", seasonal=None, damped_trend=True) #trend "add" = jeder Monat steigt/fällt Wert um festen absoluten Betrag
                                                                                                              #seasonal = "None", weil zu wenig Daten ,um eine saisonale Komponente zu erkennen
        model_fit = model.fit()
        df_forecast= model_fit.forecast(steps = future) #Prognosezeitraum festelegen
        
        #Prognosedaten mit Datumangaben austatten
        last_period = df[interval].max()
        if(interval == "Woche"):
            future_data = pd.date_range(start=last_period + pd.Timedelta(days=1), periods=future, freq='W')
        else:
            future_data = pd.date_range(start=last_period + pd.Timedelta(days=1), periods=future, freq='M') 
        
        df_forecast = pd.DataFrame({
            interval: future_data, 
            key_figure: df_forecast.values  
        })
        
        return df_forecast

    

        





