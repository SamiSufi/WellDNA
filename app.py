import io, zipfile
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from history import load_history
st.set_page_config(page_title='WellDNA | Below the surface',layout='wide')
ROOT=Path(__file__).parent
@st.cache_data
def surveys(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=[n for n in z.namelist() if n.endswith('/data/survey.parquet')]
        if len(names)!=1: raise ValueError('Expected one survey.parquet in the Volve archive')
        d=pd.read_parquet(io.BytesIO(z.read(names[0])))
    cols=['source_well_id','md','tvd','east','north','inclination','azimuth','dogleg_severity']
    if not set(cols)<=set(d.columns): raise ValueError('Missing survey columns')
    d=d.dropna(subset=['source_well_id','md','tvd','east','north']).sort_values(['source_well_id','md'])
    return d
st.title('WellDNA | Below the surface')
st.caption('Explore actual Volve wellbore geometry and historical production • Research and education')
try: d=surveys((ROOT/'volve-surveys-v16.zip').read_bytes())
except Exception as e: st.error(str(e)); st.stop()
wells=sorted(d.source_well_id.unique()); well=st.sidebar.selectbox('Explore a wellbore',wells,index=wells.index('15/9-F-1 C') if '15/9-F-1 C' in wells else 0)
w=d[d.source_well_id==well].copy(); st.sidebar.caption('Depths are referenced to mean sea level. Drag the 3D model to rotate; scroll to zoom.')
mode=st.sidebar.radio('View',['Explorer','Engineer']); color=st.sidebar.selectbox('Colour trajectory by',['md','inclination','dogleg_severity'],format_func=lambda x:{'md':'Measured depth (m)','inclination':'Inclination (°)','dogleg_severity':'Dogleg severity (°/30 m)'}[x])
a,b,c=st.columns(3);a.metric('Surveyed wellbores',len(wells));b.metric('Maximum measured depth',f'{w.md.max():,.0f} m');c.metric('Maximum vertical depth',f'{w.tvd.max():,.0f} m')
t1,t2,t3=st.tabs(['3D explorer','Production time machine','Survey data'])
with t1:
    count=st.slider('Reveal trajectory by survey station (not historical drilling time)',1,len(w),len(w)); p=w.iloc[:count]; fig=go.Figure(go.Scatter3d(x=p.east,y=p.north,z=-p.tvd,mode='lines+markers',line=dict(width=7,color=p[color].fillna(0),colorscale='Turbo',colorbar=dict(title=color),showscale=True),marker=dict(size=2),customdata=p[['md','inclination','azimuth']],hovertemplate='MD %{customdata[0]:.1f} m<br>Inclination %{customdata[1]:.1f}°<br>Azimuth %{customdata[2]:.1f}°<extra></extra>'))
    fig.update_layout(height=650,template='plotly_dark',margin=dict(l=0,r=0,t=0,b=0),scene=dict(xaxis_title='East offset (m)',yaxis_title='North offset (m)',zaxis_title='Elevation relative to MSL (m)',aspectmode='data'))
    st.plotly_chart(fig,use_container_width=True)
    st.info('This is a real surveyed path, not a reservoir or completion model. Offsets are local to each well; absolute wellhead coordinates are missing, so cross-well separation is not calculated.')
    st.write('Measured depth is distance along the well path. True vertical depth is how far below the reference level the well lies.')
    if mode=='Engineer':
        st.metric('Maximum recorded dogleg severity',f'{w.dogleg_severity.max():.2f} °/30 m'); st.line_chart(w.set_index('md')[['inclination','azimuth']]);st.line_chart(w.set_index('md')['dogleg_severity'])
with t2:
    f=st.file_uploader('Upload Volve production data.xlsx',type=['xlsx'])
    if f:
        try:
            h=load_history(f); h=h[h.well.str.strip()==well].sort_values('date')
            if h.empty: st.warning('No exact wellbore name match in production data.')
            else:
                end=st.select_slider('Historical date',options=list(h.date.dt.date.unique()),value=h.date.max().date()); p=h[h.date.dt.date<=end]; st.metric('Reported cumulative oil through date',f'{p.oil_bbl.sum():,.0f} bbl');st.line_chart(p.set_index('date')[['oil_bbl','water_bbl']]); st.line_chart(p.set_index('date')['gas_sm3']); st.caption('Reported volumes only; missing records are not estimated. No production causality inferred from trajectory.')
        except Exception as e: st.error(f'Production import failed: {e}')
    else: st.write('Use the same workbook as PetroTwin to explore actual production history.')
with t3:
    st.dataframe(w,use_container_width=True);st.download_button('Download selected survey CSV',w.to_csv(index=False),file_name='well_survey.csv'); st.caption('Source contains definitive actual surveys. Sidetracks may repeat parent stations; do not sum lengths across wells.')
st.divider();st.caption('Data: Equinor ASA and former Volve licence partners (ExxonMobil Exploration & Production Norway AS, Bayerngas Norge AS), Volve data village, EDM export Volve F.edm.xml. Standardized by Open Well Data / Daniel Delgado-Uriarte, release 1.6.0. Equinor Volve data licence. Not endorsed by providers. Not for operational or safety decisions.')
st.markdown('[Original data](https://www.equinor.com/energy/volve-data-sharing) · [Data licence](https://www.equinor.com/content/dam/statoil/documents/what-we-do/Equinor-HRS-Terms-and-conditions-for-licence-to-data-Volve.pdf)')
