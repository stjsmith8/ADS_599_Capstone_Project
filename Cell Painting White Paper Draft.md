# Allocating a Third Replicate in Cell Painting Screens

University of San Diego, ADS 599 Applied Data Science Capstone  
Aaron Gabriel, Luisa Gonzalez, and Stephanie Smith

## Executive summary

When a laboratory can repeat only a fraction of a Cell Painting screen, it needs a rule for deciding which compounds to measure again. We evaluated whether the first two measurements of a compound could help identify where a third measurement would most improve agreement with an independent fourth measurement. In the evaluation used by the current demo, the tuned Random Forest selected 49 of 488 held-out compounds at a 10% budget. The selected compounds had a mean observed improvement of 1.898 standardized distance units, compared with 0.669 expected under random allocation. The result supports testing a model-guided shortlist in a new screen before using it to allocate laboratory resources.

## Background and problem

Cell Painting uses images to measure how cells respond to a treatment. The measurements describe changes in cell shape, texture, intensity, and other properties. Repeating a measurement can improve the stability of a compound’s profile. The practical problem is deciding which compounds to repeat before the result of an additional measurement is available.

Two straightforward rules are to repeat compounds with the fewest measured objects or those whose first two profiles disagree the most. Both rules use information that is available before a third measurement. The question is whether combining those signals with more detailed morphology measurements yields a better shortlist at the same budget.

## Decision questions and scope

1. Can the first two replicates identify compounds for which a third replicate improves agreement with a separate reference?
2. At a 10% repeat budget, does the model-guided shortlist yield greater observed improvement than random selection, prioritizing low object counts, or prioritizing high profile disagreement?
3. How should a laboratory interpret the shortlist before using it in a new experiment?

The study uses 2,437 compounds with four available measurements in the FMP HepG2 subset of the [EU-OPENSCREEN Cell Painting resource](https://doi.org/10.1016/j.isci.2025.112445). The unit of analysis is a compound. The analysis covers one site and one cell line, and its outcome concerns agreement between measurements, not compound activity, efficacy, or biological mechanism.

## Approach

**Measure the benefit of adding a replicate.** Compare the average of the first two measurements (R1 and R2) with the fourth measurement (R4). Then compare the average of R1, R2, and R3 with the same R4 reference. The outcome is the first standardized Euclidean distance minus the second. A positive value means the profile moved closer to R4 when R3 was included. R4 is a separate measurement used as a reference.

**Build the ranking from information available at the decision point.** The model uses mean and minimum object count, the absolute difference in object counts, and the distance between the first two morphology profiles. The app’s model also uses 50 principal components derived from signed R1–R2 morphology differences. These components summarize how the profiles differ across measurements instead of reducing every difference to one distance. R3 and R4 determine the observed outcome; neither is a ranking input.

**Evaluate at a fixed budget.** The workflow set aside 488 compounds for evaluation and used 1,949 for development. Every strategy was compared on the same held-out set and at the same budget. Prediction error and rank correlation describe how well the model performs across compounds. Mean observed improvement within the selected group answers the laboratory’s narrower question: how much benefit did this shortlist capture?

## Results at a 10% budget

| Allocation rule | Mean observed improvement |
| --- | ---: |
| Model-guided shortlist (tuned Random Forest) | 1.898 |
| Expected random allocation | 0.669 |
| Lowest object count first | 0.239 |
| Highest morphology disagreement first | 0.218 |

The tuned Random Forest shortlist improved for 33 of 49 compounds. Its mean improvement exceeded the expected random mean by 1.228 distance units at full precision. The random benchmark is the average improvement across all eligible compounds, which is the expected mean of a uniformly random shortlist. Keeping the shortlist size fixed lets us compare the rules under the same laboratory workload.

A shortlist can capture more improvement at a fixed budget even when the model has difficulty ordering all compounds. The mean is also sensitive to a small number of large improvements. Two very low-object-count compounds influenced the result, which makes object-count eligibility and sensitivity checks important when interpreting the difference.

[Held-out strategy figure](https://github.com/stjsmith8/ADS_599_Capstone_Project/blob/bfdb53dbe38c538eeaad279139e951d662e1bce8/outputs/figures/03a_allocation_mean_improvement.png) · [App evaluation export](https://github.com/stjsmith8/ADS_599_Capstone_Project/blob/bfdb53dbe38c538eeaad279139e951d662e1bce8/user_tool/app_data/allocation_results.csv)

## How the tool supports the decision

The [Streamlit demo](https://ads599capstoneproject-vfdvdbwtsx3cufkwkp3bo7.streamlit.app/) lets the user set a repeat budget, inspect a ranked list, and export the selected compound IDs. A laboratory could use that list as a starting point for reviewing which compounds to repeat. The demo uses precomputed predictions and observed outcomes for held-out compounds; it does not score new profiles.

## Limitations and next step

The evaluation reflects an existing set of HepG2 measurements. Agreement with R4 can change because R4 itself is variable, and the results may differ at another site, in another cell line, or under different object-count criteria. Before adopting the ranking, predefine the repeat budget, eligibility criteria, and reference protocol. Then prospectively compare the model-guided shortlist with a simple benchmark on an independent screen. Report both the average improvement and the fraction of selected compounds that improved.

---

**Team review note:** These figures describe the tuned Random Forest in the app export reviewed for this draft. The earlier manuscript reports a different XGBoost run. Confirm which model and evaluation version the team will report before copying these numbers into final materials. For the notebook, place the methods and results sections next to the cells that produce the corresponding outputs. OpenAI ChatGPT assisted in revising and refining the formatting of this document.
