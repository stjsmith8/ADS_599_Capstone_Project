from pathlib import Path
import math
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='Cell Painting | Replicate allocation', layout='wide')
st.title('Cell Painting Replicate Allocation Tool')
st.caption('Research decision support • FMP HepG2 • Additional replicate R3')
st.markdown("""
This tool helps researchers prioritize compounds for an additional Cell Painting replicate (R3) when experimental resources are limited. It uses measurements from the first two replicates (R1 and R2) to estimate the potential benefit of collecting R3, using R4 as a retrospective reference.
""")
with st.expander('How to use this application', expanded=True):
    st.markdown("""
1. Choose a prioritization strategy in the sidebar.
2. Set your experimental budget as a percentage or number of compounds.
3. Open **Budget planner** to review and download the prioritized compounds.
4. Use **Compound lookup** to investigate a specific compound.
5. Open **Strategy evaluation** to compare strategies using observed outcomes.

The budget planner and compound lookup use the selected strategy and budget. Strategy evaluation compares all strategies at the selected budget. This demonstration uses held-out FMP HepG2 compounds; it does not accept new experimental measurements.
""")
FEATURES = ['Mean_Object_Count','Min_Object_Count','Object_Count_Difference','Morphological_Disagreement']
STRATEGIES = {'ML-Guided Allocation':'Tuned_Prediction','Lowest Object Count':'Min_Object_Count','Highest Morphological Disagreement':'Morphological_Disagreement','Random Allocation':None}
@st.cache_data
def load_data():
    return pd.read_csv(ROOT/'app_data'/'compounds.csv', dtype={'Metadata_EOS':str})
try:
    data = load_data()
except FileNotFoundError:
    st.error('Run Notebook 06 to generate app_data/compounds.csv before launching.')
    st.stop()

def ranked(strategy):
    if strategy == 'Random Allocation':
        return (data.sort_values('Metadata_EOS')
                .sample(frac=1, random_state=int(st.session_state.random_seed))
                .reset_index(drop=True).assign(Rank=lambda d:d.index+1))
    return data.sort_values([STRATEGIES[strategy],'Metadata_EOS'], ascending=[strategy=='Lowest Object Count',True]).reset_index(drop=True).assign(Rank=lambda d:d.index+1)

if 'random_seed' not in st.session_state:
    st.session_state.random_seed = 42

def regenerate_random():
    st.session_state.random_seed = (int(st.session_state.random_seed) + 1) % (2**32)

st.sidebar.header('Allocation settings')
strategy = st.sidebar.selectbox('Prioritization strategy', list(STRATEGIES))
with st.sidebar.expander('About the strategies'):
    st.markdown("""
- **ML-Guided Allocation:** Prioritizes compounds with the highest predicted improvement using the final hyperparameter-tuned XGBoost model.
- **Lowest Object Count:** Prioritizes compounds with the lowest minimum object count across R1 and R2.
- **Highest Morphological Disagreement:** Prioritizes compounds with the greatest morphological disagreement between R1 and R2.
- **Random Allocation:** Selects compounds uniformly at random without replacement, independently of predictions and predictor values.
""")
if strategy == 'Random Allocation':
    st.sidebar.number_input('Random seed', min_value=0, max_value=2**32-1, key='random_seed', step=1)
    st.sidebar.button('Regenerate Random Selection', on_click=regenerate_random)
    st.sidebar.caption('Keep the same seed to reproduce the selection. Changing the budget preserves the randomized order.')
st.sidebar.caption('The budget specifies how many compounds can receive one additional replicate. Percentage budgets are rounded up to a whole compound.')
mode = st.sidebar.radio('Budget unit',['Percentage','Number of compounds'])
if mode == 'Percentage':
    pct = st.sidebar.slider('Compounds receiving R3 (%)',1,100,10)
    n = math.ceil(len(data)*pct/100)
else:
    n = st.sidebar.number_input('Number of compounds',1,len(data),min(49,len(data)))
r = ranked(strategy)
selected = r.head(n)
st.warning('Predictions are uncertain and are not guarantees of improvement. This demonstration covers existing held-out compounds, not new compounds or other laboratories. Use alongside scientific judgment.')
a,b,c = st.tabs(['Budget planner','Compound lookup','Strategy evaluation'])
with a:
    st.subheader('Recommended compounds')
    st.write('Use this tab to decide which compounds should receive an additional replicate under your available budget. Rank 1 is the highest priority under a deterministic strategy. For random allocation, rank is simply the position in a seeded random ordering.')
    with st.expander('How to interpret the recommendations'):
        st.markdown("""
- **Available compounds:** Total number of compounds in this demonstration.
- **Additional replicates:** Number of compounds selected to receive R3.
- **Coverage:** Percentage of compounds selected.
- **Predicted improvement:** Estimated reduction in morphological distance to R4 after adding R3. Positive values indicate expected improvement; negative values indicate expected worsening.

The table shows only compounds within your budget. Download the CSV to retain the allocation list. A fixed budget can include compounds with negative predicted improvement; review these before committing resources.
""")
    x,y,z = st.columns(3)
    x.metric('Available compounds',len(data)); y.metric('Additional replicates',n); z.metric('Coverage',f'{100*n/len(data):.1f}%')
    cols = ['Rank','Metadata_EOS','Tuned_Prediction']+FEATURES
    st.caption('Rank follows the selected strategy. Predicted improvement is in standardized Euclidean-distance units; positive values favor adding R3.')
    st.dataframe(selected[cols], hide_index=True, use_container_width=True, column_config={'Metadata_EOS':'Compound ID','Tuned_Prediction':'Predicted improvement','Mean_Object_Count':'Mean object count','Min_Object_Count':'Minimum object count','Object_Count_Difference':'Object count difference','Morphological_Disagreement':'Morphological disagreement'})
    negative_count = int((selected.Tuned_Prediction < 0).sum())
    if negative_count:
        st.info(f'{negative_count} selected compounds have negative predicted improvement. Review these before allocating resources.')
    export = selected[cols].copy()
    export['Strategy'] = strategy
    if strategy == 'Random Allocation':
        export['Random_Seed'] = int(st.session_state.random_seed)
        st.caption(f'Random seed: {st.session_state.random_seed}. Predictions are shown for context only and do not influence random selection.')
    st.download_button('Download allocation CSV',export.to_csv(index=False),'replicate_allocation.csv','text/csv')
with b:
    st.subheader('Find a compound')
    st.write('Search by compound ID to examine its priority, predicted benefit, and initial replicate measurements. The budget decision indicates whether the compound is included under the current sidebar settings.')
    with st.expander('What do the predictor measurements mean?'):
        st.markdown("""
- **Mean Object Count:** Average number of detected objects across R1 and R2.
- **Min Object Count:** Lower object count across the two replicates.
- **Object Count Difference:** Absolute difference in object counts between R1 and R2.
- **Morphological Disagreement:** Standardized Euclidean distance between the initial morphological profiles.

Compare ranks across strategies to see whether the compound is consistently prioritized. The displayed prediction is from tuned XGBoost, even when another ranking strategy is selected.
""")
    cid = st.selectbox('Compound ID',sorted(data.Metadata_EOS.unique()))
    row = r.loc[r.Metadata_EOS==cid].iloc[0]
    x,y,z=st.columns(3)
    x.metric('Rank',f'{row.Rank} / {len(data)}'); y.metric('Predicted improvement',f'{row.Tuned_Prediction:.3f}'); z.metric('Budget decision','Selected' if row.Rank<=n else 'Not selected')
    if strategy == 'Random Allocation':
        st.info(f'Each compound has a {100*n/len(data):.2f}% inclusion probability under uniform random sampling. The displayed selection is for seed {st.session_state.random_seed}; random rank is not a scientific priority score.')
    st.write('Ranks by strategy (random rank is a seeded draw)')
    st.dataframe(pd.DataFrame([{'Strategy':s,'Rank':int(ranked(s).loc[lambda d:d.Metadata_EOS==cid,'Rank'].iloc[0])} for s in STRATEGIES]),hide_index=True)
    st.write('Initial replicate measurements (R1 and R2)')
    st.dataframe(row[FEATURES].rename('Value').to_frame(),use_container_width=True)
    st.caption('These inputs describe object abundance and morphological disagreement; they do not establish causal effects or individual prediction confidence.')
with c:
    st.subheader('Observed outcomes at the selected budget')
    st.write('Use this tab to assess how alternative allocation strategies would have performed on the same held-out compounds and budget. Higher mean actual improvement and percent improved indicate better retrospective outcomes.')
    with st.expander('How to interpret the evaluation results'):
        st.markdown("""
- **Mean actual improvement:** Average reduction in distance to R4 after adding R3 among selected compounds. Negative values indicate worsening agreement.
- **Percent improved:** Percentage of selected compounds with strictly positive observed improvement.
- **Random Allocation (expected):** Expected performance of uniformly random selection without replacement, calculated across all available compounds.

**Predictive performance metrics**

- **MAE:** Average absolute prediction error; lower is better.
- **RMSE:** Prediction error with greater weight on large errors; lower is better.
- **R²:** Performance relative to the observed mean benchmark; higher is better, and negative values indicate worse performance than that benchmark.
- **Spearman:** Rank correlation between predicted and observed improvement; higher positive values indicate better ranking agreement.

R4 is an experimental reference, not ground truth. These comparisons do not establish statistical significance or guarantee performance on new compounds.
""")
    st.caption('Retrospective only: R3/R4 outcomes are used here for evaluation, never for ranking. Random is the exact expected benchmark, not the observed outcome of the current seeded draw.')
    results=[]
    for s in STRATEGIES:
        if s == 'Random Allocation':
            continue
        v=ranked(s).head(n).Actual_Improvement
        results.append({'Strategy':s,'Mean actual improvement':v.mean(),'Percent improved':100*(v>0).mean()})
    v=data.Actual_Improvement
    results.append({'Strategy':'Random Allocation (expected)','Mean actual improvement':v.mean(),'Percent improved':100*(v>0).mean()})
    table=pd.DataFrame(results).set_index('Strategy')
    st.dataframe(table.round(3)); st.bar_chart(table['Mean actual improvement'])
    metrics=ROOT/'app_data'/'metrics.csv'
    if metrics.exists():
        st.subheader('ML-guided allocation: predictive performance')
        model_metrics = pd.read_csv(metrics, index_col=0)
        st.dataframe(model_metrics.loc[['Tuned XGBoost']].rename(index={'Tuned XGBoost':'ML-Guided Allocation'}).round(4))
    st.caption('Low predictive R² and weak rank correlations limit confidence. Budget comparisons are descriptive, not significance tests. The held-out set was examined during earlier project iterations.')
