import streamlit as st
from add_update_ui import add_update
from analytics_ui import analytics_tab
from analytics_by_month import analytics_months

API_URL = "http://localhost:8000"

tab1, tab2, tab3 = st.tabs(["Add/Update","Analytics By Category","Analytics By Months"])
with tab1:
    add_update()
with tab2:
    analytics_tab()
with tab3:
    analytics_months()    

    