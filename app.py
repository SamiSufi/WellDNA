import io, json, zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from history import load_history
ROOT=Path(__file__).parent
st.set_page_config(page_title='WellDNA | Below the surface',page_icon='🌊',layout='wide',initial_sidebar_state='collapsed')
st.markdown('''<style>.stApp {background:#0b1524;color:#eaf3ff} [data-testid="stHeader"]{background:#0b1524} .block-container{padding-top:2rem;max-width:1200px} h1,h2,h3,p,label,[data-testid="stMetricValue"],[data-testid="stMetricLabel"]{color:#eaf3ff!important} [data-testid="stMetric"]{background:#13263b;border:1px solid #27435a;border-radius:14px;padding:14px} [data-testid="stCaptionContainer"] p{color:#a4b9cd!important} [data-testid="stSidebar"]{display:none} </style>''',unsafe_allow_html=True)
@st.cache_data
def surveys(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=[n for n in z.namelist() if n.endswith('/data/survey.parquet')]
        if len(names)!=1: raise ValueError('Expected one survey table')
        d=pd.read_parquet(io.BytesIO(z.read(names[0])))
    return d.dropna(subset=['source_well_id','md','tvd','east','north']).sort_values(['source_well_id','md'])
try: d=surveys((ROOT/'volve-surveys-v16.zip').read_bytes())
except Exception as e: st.error(str(e)); st.stop()
st.markdown('''<div style="letter-spacing:3px;font-size:11px;color:#78cbd3;font-weight:600">WELLDNA / VOLVE FIELD</div>''',unsafe_allow_html=True)
st.title('Explore beneath the surface')
st.caption('BELOW THE SURFACE  •  Explore real oil wells in the Norwegian North Sea')
wells=sorted(d.source_well_id.unique())
well=st.selectbox('Choose a real well',wells,index=wells.index('15/9-F-1 C') if '15/9-F-1 C' in wells else 0)
w=d[d.source_well_id==well].copy()
page=st.radio('Explore WellDNA',['Explore in 3D','Production history','Engineering'],horizontal=True,label_visibility='collapsed')
a,b,c=st.columns(3);a.metric('Well path depth (MD)',f'{w.md.max():,.0f} m');b.metric('Vertical depth (TVD)',f'{w.tvd.max():,.0f} m');c.metric('Available wellbores',len(wells))
if page=='Explore in 3D':
    cols=['east','north','tvd','md','inclination','azimuth','dogleg_severity']
    payload=w[cols].to_json(orient='records')
    html=(ROOT/'explorer.html').read_text().replace('__SURVEY__',payload)
    components.html(html,height=700,scrolling=False)
    st.caption('Actual surveyed path; tube thickness, platform, ocean and rock layers are illustrative, not measured. Local coordinates; not for collision or operational decisions. Depth datum: mean sea level.')
    with st.expander('Alternative technical 3D view (if the interactive scene does not load)'):
        fig=go.Figure(go.Scatter3d(x=w.east,y=w.north,z=-w.tvd,mode='lines',line=dict(width=8,color=w.md,colorscale='Viridis',showscale=True)))
        fig.update_layout(template='plotly_dark',height=500,scene=dict(aspectmode='data',xaxis_title='East (m)',yaxis_title='North (m)',zaxis_title='Elevation MSL (m)'))
        st.plotly_chart(fig,use_container_width=True)
elif page=='Production history':
    st.subheader('Travel through the production record')
    st.write('See how much oil and water this well reported over time.')
    f=st.file_uploader('Volve production workbook (XLSX)',type=['xlsx'])
    if f:
        try:
            h=load_history(f); h=h[h.well.str.strip()==well].sort_values('date')
            if h.empty: st.info('No matching production history. Try 15/9-F-1 C or another producing well.')
            else:
                dates=list(h.date.dt.date.unique()); end=st.select_slider('Travel to a date',options=dates,value=dates[-1]) if len(dates)>1 else dates[0]
                p=h[h.date.dt.date<=end]; st.metric('Reported cumulative oil',f'{p.oil_bbl.sum():,.0f} barrels'); st.line_chart(p.set_index('date')[['oil_bbl','water_bbl']]); st.line_chart(p.set_index('date')['gas_sm3']); st.caption('Reported volumes only; missing records not estimated.')
        except Exception as e: st.error(f'Production import failed: {e}')
    else: st.caption('Upload the same Volve production workbook used in PetroTwin. It is not bundled because redistribution rights for that copy have not been verified.')
else:
    st.subheader('Survey engineering'); st.caption('Actual survey stations • depths referenced to mean sea level')
    a,b,c=st.columns(3);a.metric('Max inclination',f'{w.inclination.max():.2f}°');b.metric('Max dogleg severity',f'{w.dogleg_severity.max():.2f}°/30 m');c.metric('Survey stations',len(w))
    for col,label in [('inclination','Inclination (°)'),('azimuth','Azimuth (°)'),('dogleg_severity','Dogleg severity (°/30 m)')]:
        st.write(label); st.line_chart(w.set_index('md')[col])
    with st.expander('View and download actual survey stations'):
        st.dataframe(w,use_container_width=True); st.download_button('Download CSV',w.to_csv(index=False),file_name='well_survey.csv')
st.divider(); st.caption('Data: Equinor ASA and former Volve licence partners (ExxonMobil Exploration & Production Norway AS, Bayerngas Norge AS), Volve data village, EDM export Volve F.edm.xml. Standardized by Open Well Data / Daniel Delgado-Uriarte, release 1.6.0. Equinor Volve data licence. Not endorsed by providers. Research and education only.')
st.markdown('[Original data](https://www.equinor.com/energy/volve-data-sharing) · [Data licence](https://www.equinor.com/content/dam/statoil/documents/what-we-do/Equinor-HRS-Terms-and-conditions-for-licence-to-data-Volve.pdf)')
