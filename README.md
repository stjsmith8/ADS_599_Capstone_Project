# Cell Painting Replicate Allocation

University of San Diego, ADS 599 Applied Data Science Capstone  
Aaron Gabriel, Luisa Gonzalez, and Stephanie Smith

## Project overview

We evaluated whether the first two Cell Painting measurements of a compound could identify cases in which a third measurement would improve agreement with a separate fourth measurement. In a holdout of 488 FMP HepG2 compounds, the tuned Random Forest used in the demonstration selected 49 compounds at a 10% repeat budget. The selected profiles improved by an average of 1.898 standardized Euclidean distance units, compared with 0.669 expected under uniform random allocation. At that budget, the model-guided shortlist also had a higher mean improvement than either the lowest-count or highest-disagreement shortlist.

[Run the demo](#run-the-demo) · [Data and method](#data-and-method) · [Held-out results](#held-out-results) · [Repository guide](#repository-guide) · [Limitations](#limitations)

## Run the demo

Open the [hosted Cell Painting Replicate Allocation Tool](https://ads599capstoneproject-vfdvdbwtsx3cufkwkp3bo7.streamlit.app/) or run the following commands from the repository root:

```bash
python -m pip install -r user_tool/requirements.txt
python -m streamlit run user_tool/app.py
```

Open the local URL printed in the terminal. In **Budget planner**, select **ML-Guided Allocation** and set the budget to **10%**. The app displays the 49 selected compounds and exports the shortlist as `replicate_allocation.csv`. **Compound lookup** displays the recommendation for an individual compound. **Strategy evaluation** compares observed outcomes under alternative allocation rules.

The demo reads precomputed scores and outcomes from the committed CSV files in `user_tool/app_data/`. These files supply the demo’s full set of eligible compounds and allow it to run without the source profiles or a model training run.

## Data and method

We analyzed FMP HepG2 profiles from the [EU-OPENSCREEN Cell Painting resource described by Wolff et al. (2025)](https://doi.org/10.1016/j.isci.2025.112445). The analysis retained 2,437 compounds with one measurement in each of four replicate batches (R1–R4). We split the data by compound ID, using 1,949 compounds for development and 488 for held-out evaluation.

All predictors used by the app are derived from R1 and R2. Four summarize the two measurements: mean object count, minimum object count, absolute difference in object counts, and morphological disagreement. Another 50 are principal components of the signed differences between individual morphology features. This representation retains information about which features differ across the first two measurements.

We calculated the outcome by subtracting the distance between the three-replicate mean (R1–R3) and R4 from the distance between the two-replicate mean (R1–R2) and R4. Both comparisons used standardized Euclidean distance. Positive values indicate that including R3 brought the mean profile closer to R4.

## Held-out results

The table reports the 10% budget comparison for the tuned Random Forest used by the app, as recorded in the [app evaluation export](user_tool/app_data/allocation_results.csv). The [full evaluation export](outputs/final_model_summary.csv) includes additional Random Forest and XGBoost comparisons.

| Allocation strategy | Mean observed improvement at 10% (standardized distance units) |
| --- | ---: |
| ML-guided (tuned Random Forest) | 1.898 |
| Uniform random allocation (expected value) | 0.669 |
| Lowest object count first | 0.239 |
| Highest morphological disagreement first | 0.218 |

Of the 49 compounds selected by the tuned Random Forest, 33 moved closer to R4 after R3 was included. The random benchmark is the mean over all eligible held-out compounds, which equals the expected mean of a uniformly sampled shortlist of the same size. Because the shortlist size was fixed, the differences in mean improvement reflect which compounds each rule prioritized.

![Held-out allocation performance by strategy and budget](outputs/figures/03a_allocation_mean_improvement.png)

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

To reproduce the research workflow, install the dependencies in `other_materials/requirements.txt` and obtain the team’s prepared `FMP.csv`. The [source archive](https://zenodo.org/records/13309566) contains the underlying profiles; obtain the prepared input separately. Set the configured Colab or Google Drive paths before running notebooks 01–06 in order. To regenerate only the app files from the committed evaluation exports, start with notebook 06 and point it to the repository’s `outputs/` directory.

## Limitations

The holdout came from a single imaging site and one cell line. R4 was acquired separately and is subject to measurement variability, so the outcome is defined relative to that replicate. Differences in imaging conditions or object-count eligibility could change both the pool of compounds available for selection and the gains observed at a fixed budget. A prospective evaluation should specify the shortlist rule, eligibility criteria, repeat budget, and reference protocol before comparing allocation strategies on an independently acquired screen.

## Drafting acknowledgment

OpenAI ChatGPT assisted with revising the README from the team’s repository and evaluation exports. 