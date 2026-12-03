import io,json,zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from plotly.offline import get_plotlyjs
import streamlit as st
import streamlit.components.v1 as components
from history import load_history
ROOT=Path(__file__).parent
st.set_page_config(page_title='WellDNA | Subsurface Atlas',page_icon='🌍',layout='wide',initial_sidebar_state='collapsed')
st.markdown('''<style>.stApp,[data-testid="stHeader"]{background:#f8f5ed;color:#263b34}.block-container{padding-top:2rem;max-width:1440px}h1,h2,h3{color:#263b34!important;letter-spacing:-.035em}[data-testid="stMetric"]{background:#fffcf6;border:1px solid #e2d9c9;border-radius:12px;padding:14px}[data-testid="stMetricValue"]{color:#176f65}[data-testid="stCaptionContainer"] p{color:#626e62!important}[data-testid="stSidebar"]{display:none} div[data-testid="stTabs"] button{font-weight:600}</style>''',unsafe_allow_html=True)
@st.cache_data
def surveys(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=[n for n in z.namelist() if n.endswith('/data/survey.parquet')]
        if len(names)!=1: raise ValueError('Expected exactly one survey table')
        d=pd.read_parquet(io.BytesIO(z.read(names[0])))
    required=['source_well_id','md','tvd','east','north','inclination','azimuth','dogleg_severity']
    if not set(required)<=set(d.columns): raise ValueError('Missing survey fields')
    return d.dropna(subset=required[:5]).sort_values(['source_well_id','md'],kind='stable')
@st.cache_resource
def js_bundle(): return get_plotlyjs()
@st.cache_data
def history(raw): return load_history(io.BytesIO(raw))
def styled(fig,height=340):
    fig.update_layout(template='plotly_white',height=height,paper_bgcolor='#fffcf6',plot_bgcolor='#fffcf6',font=dict(color='#34473c'),margin=dict(l=30,r=20,t=35,b=35),legend=dict(orientation='h',y=1.1),hovermode='x unified')
    fig.update_xaxes(gridcolor='#e8e0d2');fig.update_yaxes(gridcolor='#e8e0d2');return fig
try:d=surveys((ROOT/'volve-surveys-v16.zip').read_bytes())
except Exception as e:st.error(f'Unable to read bundled survey data: {e}');st.stop()
st.markdown('<div style="font-size:11px;color:#176f65;font-weight:750;letter-spacing:2.3px">WELLDNA &nbsp; / &nbsp; SUBSURFACE ATLAS</div>',unsafe_allow_html=True)
st.title('A world beneath the waves')
st.caption('Explore real well trajectories from the Volve field, Norwegian North Sea. Built for the curious and the technically minded.')
wells=sorted(d.source_well_id.unique()); well=st.selectbox('Choose a wellbore',wells,index=wells.index('15/9-F-1 C') if '15/9-F-1 C' in wells else 0)
w=d[d.source_well_id==well].copy()
a,b,c=st.columns(3);a.metric('Measured depth (MSL)',f'{w.md.max():,.0f} m');b.metric('Maximum vertical depth (MSL)',f'{w.tvd.max():,.0f} m');c.metric('Surveyed wellbores',len(wells))
page=st.radio('Explore WellDNA',['Explore','Well history','Engineering'],horizontal=True,label_visibility='collapsed')
if page=='Explore':
    cols=['east','north','tvd','md','inclination','azimuth','dogleg_severity']
    template=(ROOT/'explorer.html').read_text(encoding='utf-8')
    html=template.replace('__SURVEY__',w[cols].to_json(orient='records')).replace('__WELL__',json.dumps(str(well)).replace('<','\\u003c')).replace('__PLOTLY_JS__',js_bundle())
    components.html(html,height=850,scrolling=True)
    st.caption('Actual survey stations, joined by straight segments. Tube diameter and platform scale are exaggerated for readability. Local offsets only; not a field-wide map. Depth datum: mean sea level. All geological strata are conceptual.')
    with st.expander('Technical 3D fallback'):
        fig=go.Figure(go.Scatter3d(x=w.east,y=w.north,z=-w.tvd,mode='lines',line=dict(width=8,color=w.md,colorscale='Viridis',showscale=True)))
        fig.update_layout(template='plotly_white',height=520,scene=dict(aspectmode='data',xaxis_title='East offset (m)',yaxis_title='North offset (m)',zaxis_title='Elevation MSL (m)'));st.plotly_chart(fig,use_container_width=True)
elif page=='Well history':
    st.subheader('A well through time');st.caption('Explore historical reported production. The original workbook is required; it is not redistributed with this application.')
    f=st.file_uploader('Volve production workbook (.xlsx)',type=['xlsx'],key='history_file')
    if f is not None:st.session_state['history_raw']=f.getvalue()
    if 'history_raw' in st.session_state:
        try:
            h=history(st.session_state['history_raw']); h=h[h.well.str.strip()==well].sort_values('date')
            if h.empty:st.info('No matching production records. Choose a producing well such as 15/9-F-1 C.')
            else:
                dates=list(h.date.dt.date.unique());end=st.select_slider('Travel to a date',options=dates,value=dates[-1],key='timeline_'+well) if len(dates)>1 else dates[0]
                p=h[h.date.dt.date<=end];a,b,c=st.columns(3);a.metric('Reported oil',f'{p.oil_bbl.sum(min_count=1):,.0f} bbl');b.metric('Reported water',f'{p.water_bbl.sum(min_count=1):,.0f} bbl');c.metric('Reported gas',f'{p.gas_sm3.sum(min_count=1):,.0f} Sm³')
                fig=go.Figure();fig.add_scatter(x=p.date,y=p.oil_bbl,name='Oil',line_color='#99643b');fig.add_scatter(x=p.date,y=p.water_bbl,name='Water',line_color='#438d9a');fig.update_yaxes(title='Reported daily volume (bbl)');st.plotly_chart(styled(fig,390),use_container_width=True)
                fig=go.Figure(go.Scatter(x=p.date,y=p.gas_sm3,name='Gas',line_color='#59866c'));fig.update_yaxes(title='Gas (Sm³/day)');st.plotly_chart(styled(fig,300),use_container_width=True)
                st.download_button('Download visible production history',p.to_csv(index=False),'well_history.csv');st.caption('Reported volumes only; missing records are not estimated. Production records are not evidence of specific intervention events.')
        except Exception as e:st.error(f'Production import failed: {e}')
    else:st.info('Upload the same Volve production workbook used in PetroTwin.')
else:
    st.subheader('Survey engineering');st.caption('Actual recorded station parameters · MSL depth datum · local coordinates')
    a,b,c=st.columns(3);a.metric('Max inclination',f'{w.inclination.max():.2f}°');b.metric('Max dogleg severity',f'{w.dogleg_severity.max():.2f}°/30 m');c.metric('Survey stations',len(w))
    fig=make_subplots(rows=3,cols=1,shared_xaxes=True,vertical_spacing=.08,subplot_titles=['Inclination (°)','Azimuth (°)','Dogleg severity (°/30 m)']);
    for i,(col,color) in enumerate([('inclination','#176f65'),('azimuth','#a0784e'),('dogleg_severity','#a54d39')],1):fig.add_scatter(x=w.md,y=w[col],name=col,line_color=color,showlegend=False,row=i,col=1)
    fig.update_xaxes(title_text='Measured depth (m MSL)',row=3,col=1);st.plotly_chart(styled(fig,650),use_container_width=True)
    st.dataframe(w[['md','tvd','inclination','azimuth','dogleg_severity','east','north']],use_container_width=True,hide_index=True);st.download_button('Download original survey columns (CSV)',w.to_csv(index=False),'well_survey.csv')
st.divider();st.caption('Data: Equinor ASA and former Volve licence partners (ExxonMobil Exploration & Production Norway AS, Bayerngas Norge AS), Volve data village, EDM export Volve F.edm.xml. Standardized by Open Well Data / Daniel Delgado-Uriarte, release 1.6.0. Equinor Volve data licence. Not endorsed by providers. Education and research only; not for operations, well collision, safety or investment decisions.')
st.markdown('[Original data](https://www.equinor.com/energy/volve-data-sharing) · [Data licence](https://www.equinor.com/content/dam/statoil/documents/what-we-do/Equinor-HRS-Terms-and-conditions-for-licence-to-data-Volve.pdf)')
