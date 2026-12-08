# Cell Painting Replicate Allocation

University of San Diego, ADS 599 Applied Data Science Capstone  
Aaron Gabriel, Luisa Gonzalez, and Stephanie Smith

## Project overview

A screening team may have enough time to measure only a fraction of its compounds a third time. We evaluated whether the first two Cell Painting measurements could help the team decide which compounds to remeasure. On a holdout of 488 FMP HepG2 compounds, the tuned Random Forest produced higher mean improvement than all three non-model allocation rules at 10%, 20%, and 30% repeat budgets. A 10% budget meant selecting 49 of the 488 compounds for a third measurement. At that budget, the selected profiles moved 1.898 standardized Euclidean distance units closer to a separate fourth measurement on average, compared with 0.669 expected under uniform random selection. The comparison shows how a screening team could prioritize repeats within an existing budget.

[Repository Structure](#repository-structure) · [Run the demo](#run-the-demo) · [Data and method](#data-and-method) · [Held-out results](#held-out-results) · [Repository guide](#repository-guide) · [Limitations](#limitations)

## Repository Structure

```text
ADS_599_Capstone_Project/
│
├── data/
│   └── raw/
│       └── README.md
│
├── code_library/
│   ├── 01_eda.ipynb
│   ├── 02_preprocessing_and_features.ipynb
│   ├── 03_modeling.ipynb
│   ├── 04_model_tuning.ipynb
│   ├── 05_model_evaluation.ipynb
│   └── 06_user_tool.ipynb
│
├── outputs/
│   └── figures/
│
├── user_tool/
│   ├── app.py
│   ├── requirements.txt
│   └── app_data/
│
├── other_materials/
│   └── requirements.txt
│
├── .gitignore
└── README.md
```

The original dataset and large intermediate files are excluded
from the repository.

## Run the demo

Open the [hosted Cell Painting Replicate Allocation Tool](https://ads599capstoneproject-vfdvdbwtsx3cufkwkp3bo7.streamlit.app/) or run the following commands from the repository root:

```bash
python -m pip install -r user_tool/requirements.txt
python -m streamlit run user_tool/app.py
```

Open the local URL printed in the terminal. In **Budget planner**, select **ML-Guided Allocation** and set the budget to **10%**. The app displays the 49 selected compounds and exports the shortlist as `replicate_allocation.csv`. **Compound lookup** displays the recommendation for an individual compound. **Strategy evaluation** compares observed outcomes under alternative allocation rules.

The demo reads precomputed scores and outcomes from the committed CSV files in `user_tool/app_data/`. These files allow the demo to run without the source profiles or a model training run. The demo uses the compounds already evaluated by the team. Scoring a new screen would require a separate workflow.

## Data and method

We analyzed FMP HepG2 profiles from the [EU-OPENSCREEN Cell Painting resource described by Wolff et al. (2025)](https://doi.org/10.1016/j.isci.2025.112445). The analysis retained 2,437 compounds with one measurement in each of four replicate batches (R1–R4). We split the data by compound ID, using 1,949 compounds for development and 488 for held-out evaluation.

All predictors used by the app are derived from R1 and R2. Four summarize the two measurements: mean object count, minimum object count, absolute difference in object counts, and morphological disagreement. Another 50 are principal components of the signed differences between individual morphology features. This representation retains information about which features differ across the first two measurements.

We calculated the outcome by subtracting the distance between the three-replicate mean (R1–R3) and R4 from the distance between the two-replicate mean (R1–R2) and R4. Both comparisons used standardized Euclidean distance. Positive values indicate that including R3 brought the mean profile closer to R4.

## Held-out results

### Allocation performance

The repeat budget is the share of eligible compounds selected for a third measurement. The [committed allocation export](user_tool/app_data/allocation_results.csv) reports mean observed improvement in standardized Euclidean distance units. Positive values mean that including the third measurement brought the compound profile closer to the fourth measurement (R4), which served as the reference.

| Allocation strategy | 10% (49 compounds) | 20% (98 compounds) | 30% (147 compounds) |
| --- | ---: | ---: | ---: |
| Tuned Random Forest | 1.898 | 1.950 | 1.843 |
| Uniform random allocation (expected) | 0.669 | 0.669 | 0.669 |
| Lowest object count first | 0.239 | 0.853 | 0.775 |
| Highest morphological disagreement first | 0.218 | 0.254 | 0.164 |

At the 10% budget, 33 of the 49 compounds selected by the tuned Random Forest moved closer to R4. The random benchmark is the mean across all 488 eligible compounds, which equals the expected mean of a uniformly sampled shortlist of a given size. The tuned Random Forest had the highest mean improvement among the four allocation rules shown at each budget. These comparisons describe the held-out data.

![Mean observed improvement by allocation strategy at the 10%, 20%, and 30% repeat budgets](outputs/figures/03a_allocation_mean_improvement.png)

### Predictive performance

| Model used in the app | MAE | RMSE | R² | Spearman ρ |
| --- | ---: | ---: | ---: | ---: |
| Tuned Random Forest | 2.182 | 2.859 | 0.143 | 0.316 |

MAE and RMSE are in standardized distance units. These measures summarize the size of prediction errors, while Spearman correlation measures agreement between predicted and observed ranks. The ranking agreement was modest (ρ = 0.316), so a high rank should be treated as a reason to review a compound for remeasurement. The [held-out predictive metrics](outputs/final_test_metrics.csv) and [model comparison export](outputs/final_model_summary.csv) report the Random Forest and XGBoost comparisons.

## Repository guide

| File or folder | Purpose |
| --- | --- |
| [01 EDA](code_library/01_eda.ipynb) | Assess compound eligibility, data quality, and replicate agreement. |
| [02 Preprocessing and features](code_library/02_preprocessing_and_features.ipynb) | Split the data by compound, construct predictors, and calculate observed improvement. |
| [03 Modeling](code_library/03_modeling.ipynb) | Compare baseline models and evaluate the addition of PCA inputs. |
| [04 Model tuning](code_library/04_model_tuning.ipynb) | Tune model and PCA settings on the development data. |
| [05 Model evaluation](code_library/05_model_evaluation.ipynb) | Compare prediction and allocation performance on held-out compounds and examine sensitivity to low object counts. |
| [06 User tool](code_library/06_user_tool.ipynb) | Generate the data exports used by the Streamlit app. |
| [outputs](outputs/) | Model evaluation exports and figures. |
| [user_tool](user_tool/) | App source, dependencies, and bundled demo data. |

### To reproduce the analysis:

### 1. Clone the Repository

```bash
git clone https://github.com/stjsmith8/ADS_599_Capstone_Project.git
cd ADS_599_Capstone_Project
```

### 2. Install Research Dependencies

```bash
python -m pip install -r other_materials/requirements.txt
```

### 3. Obtain the Source Data

Refer to the [Data Availability](#data-availability) section
and [Raw Data Documentation](data/raw/README.md).

The research notebooks were developed using Google Colab and
Google Drive for storage of the large input and intermediate
datasets.

Configure the data paths in the notebooks to match your
local environment or Google Drive directory.

### 4. Execute the Research Notebooks

The notebooks are numbered according to the research workflow
and should be run sequentially from Notebook 01 through
Notebook 06.

## Limitations

The retrospective holdout came from a single imaging site and one cell line (HepG2). R4 was acquired separately and is subject to measurement variability, so the outcome is defined relative to that replicate. Differences in imaging conditions or object-count eligibility could change both the pool of compounds available for selection and the gains observed at a fixed budget. A prospective evaluation should specify the shortlist rule, eligibility criteria, repeat budget, and reference protocol before comparing allocation strategies on an independently acquired screen.

## Drafting acknowledgment

OpenAI ChatGPT assisted with revising the README from the team’s repository and evaluation exports.
