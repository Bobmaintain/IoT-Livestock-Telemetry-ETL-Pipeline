import pandas as pd
import streamlit as st

from pathlib import Path

st.set_page_config(page_title='Livestock Telemetry Monitor', layout='wide')
st.title('IoT Livestock Telemetry Monitor')

p = Path('data/processed/curated_livestock_telemetry.csv')

if not p.exists(): 
    st.info('Run python -m livestock_etl.cli first.') 
    
st.stop()
df=pd.read_csv(p, parse_dates=['log_timestamp']) 

a, b, c = st.columns(3)
 
a.metric('Curated records', len(df)) 
b.metric('Animals monitored', df.animal_id.nunique()) 
c.metric('Temperature anomalies', int(df.temperature_anomaly.sum()))

st.subheader('Body temperature over time') 
st.line_chart(df.dropna(subset=['body_temp_c']).set_index('log_timestamp')['body_temp_c']) 
st.subheader('Curated telemetry') 
st.dataframe(df, use_container_width=True)
