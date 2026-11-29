from pathlib import Path
import math
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='Cell Painting | Replicate allocation', layout='wide')
st.title('Cell Painting replicate allocation')
st.caption('Research decision support • FMP HepG2 • Additional replicate R3')
FEATURES = ['Mean_Object_Count','Min_Object_Count','Object_Count_Difference','Morphological_Disagreement']
STRATEGIES = {'Tuned XGBoost':'Tuned_Prediction','Baseline XGBoost':'Baseline_Prediction','Lowest Object Count':'Min_Object_Count','Highest Disagreement':'Morphological_Disagreement'}
@st.cache_data
def load_data():
    return pd.read_csv(ROOT/'app_data'/'compounds.csv', dtype={'Metadata_EOS':str})
try:
    data = load_data()
except FileNotFoundError:
    st.error('Run Notebook 06 to generate app_data/compounds.csv before launching.')
    st.stop()

def ranked(strategy):
    return data.sort_values([STRATEGIES[strategy],'Metadata_EOS'], ascending=[strategy=='Lowest Object Count',True]).reset_index(drop=True).assign(Rank=lambda d:d.index+1)

st.sidebar.header('Allocation settings')
strategy = st.sidebar.selectbox('Prioritization strategy', list(STRATEGIES))
mode = st.sidebar.radio('Budget unit',['Percentage','Number of compounds'])
if mode == 'Percentage':
    pct = st.sidebar.slider('Compounds receiving R3 (%)',1,100,10)
    n = math.ceil(len(data)*pct/100)
else:
    n = st.sidebar.number_input('Number of compounds',1,len(data),min(49,len(data)))
r = ranked(strategy)
selected = r.head(n)
st.warning('Predictions are uncertain and are not guarantees of improvement. This retrospective tool covers existing held-out compounds, not new compounds or other laboratories. Use alongside scientific judgment.')
a,b,c = st.tabs(['Budget planner','Compound lookup','Retrospective evaluation'])
with a:
    st.subheader('Recommended compounds')
    x,y,z = st.columns(3)
    x.metric('Available compounds',len(data)); y.metric('Additional replicates',n); z.metric('Coverage',f'{100*n/len(data):.1f}%')
    cols = ['Rank','Metadata_EOS','Tuned_Prediction','Baseline_Prediction']+FEATURES
    st.caption('Rank follows the selected strategy. Predicted improvement is in standardized Euclidean-distance units; positive values favor adding R3.')
    st.dataframe(selected[cols],hide_index=True,use_container_width=True)
    st.download_button('Download allocation CSV',selected[cols].to_csv(index=False),'replicate_allocation.csv','text/csv')
with b:
    st.subheader('Find a compound')
    cid = st.selectbox('Compound ID',sorted(data.Metadata_EOS.unique()))
    row = r.loc[r.Metadata_EOS==cid].iloc[0]
    x,y,z=st.columns(3)
    x.metric('Rank',f'{row.Rank} / {len(data)}'); y.metric('Tuned predicted improvement',f'{row.Tuned_Prediction:.3f}'); z.metric('Budget decision','Selected' if row.Rank<=n else 'Not selected')
    st.write('Ranks by strategy')
    st.dataframe(pd.DataFrame([{'Strategy':s,'Rank':int(ranked(s).loc[lambda d:d.Metadata_EOS==cid,'Rank'].iloc[0])} for s in STRATEGIES]),hide_index=True)
    st.write('Initial replicate measurements (R1 and R2)')
    st.dataframe(row[FEATURES].rename('Value').to_frame(),use_container_width=True)
    st.caption('These inputs describe object abundance and morphological disagreement; they do not establish causal effects or individual prediction confidence.')
with c:
    st.subheader('Observed outcomes at the selected budget')
    st.caption('Retrospective only: R3/R4 outcomes are used here for evaluation, never for ranking. Random is the exact expected benchmark.')
    results=[]
    for s in STRATEGIES:
        v=ranked(s).head(n).Actual_Improvement
        results.append({'Strategy':s,'Mean actual improvement':v.mean(),'Percent improved':100*(v>0).mean()})
    v=data.Actual_Improvement
    results.append({'Strategy':'Random (expected)','Mean actual improvement':v.mean(),'Percent improved':100*(v>0).mean()})
    table=pd.DataFrame(results).set_index('Strategy')
    st.dataframe(table.round(3)); st.bar_chart(table['Mean actual improvement'])
    metrics=ROOT/'app_data'/'metrics.csv'
    if metrics.exists():
        st.subheader('Held-out predictive performance'); st.dataframe(pd.read_csv(metrics,index_col=0).round(4))
    st.caption('Low predictive R² and weak rank correlations limit confidence. Budget comparisons are descriptive, not significance tests. The held-out set was examined during earlier project iterations.')
