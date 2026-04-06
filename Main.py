import streamlit as st
import pandas as pd
import plotly.express as px
from Reader_v2 import Reader_2
from Dashboard_v2 import Dashboard_2
from Viewer_v2 import Viewer

st.set_page_config("Dashbaord Olist", layout="wide", initial_sidebar_state="expanded") #->die Vorkonfiguration der Seite (Meta-Title)

if __name__ == "__main__":
    
    viewer = Viewer()
    viewer.dashboard_creator()

    #streamlit run Main.py -> damit kannst du das Dashboard starten, musst aber im Terminal sein, wo die Main.py liegt
