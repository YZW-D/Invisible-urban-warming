# Observed urban heat trends miss warming above local natural reference conditions

Source data and figure-generation scripts for the study of urban thermal trends in 9,713 global cities during 2001–2024.

## Repository structure

- `data/` — city-level results, statistical summaries, model coefficients, validation metrics and sensitivity results.
- `code/` — Python scripts for visualizing the reported results.
- `requirements.txt` — Python dependencies.

## Source data

| File in `data/` | Content | Related figure or table |
|---|---|---|
| `01_global_city_thermal_results.csv` | City IDs, IPCC regions, trend labels, NRH interannual variability and mean UAH | Figs. 1, 2, 4A |
| `02_nrh_sensitivity.csv` | Six natural-reference configurations | Table S6 |
| `03_statistical_sensitivity.csv` | Study-period and statistical-test sensitivity | Table S5 |
| `04_iav_group_detection_summary.csv` | Six NRH IAV groups | Fig. 3A–B |
| `05_tp_fn_signal_structure_values.csv` | Medians and quartiles for TP and FN cities | Fig. 3C |
| `06_model_b_logistic_coefficients.csv` | Standardized coefficients for the primary logistic model | Fig. 3D |
| `07_model_a_logistic_coefficients.csv` | Standardized coefficients for the complementary logistic model | Model comparison |
| `08_logistic_10fold_validation_summary.csv` | Stratified ten-fold out-of-fold validation | Fig. 3D and model comparison |
| `09_region_mechanism_summary.csv` | Regional counts and signal-structure statistics | Fig. 4B–D |
| `10_region_correlation.csv` | Regional Spearman correlations | Fig. 4C–D |
| `11_continuity_validation.csv` | Regional pseudo-missing validation summary, transcribed from supplementary Table S3 | Table S3 |
| `12_regional_detection_wilson.csv` | Regional detection summary and 95% Wilson intervals derived from Data 09 | Table S4 variables |

OUH denotes observed urban heat, NRH natural-reference heat and UAH urban-added heat. Annual thermal values are expressed in °C, Sen slopes in °C yr⁻¹, detrended NRH IAV in °C, and the ratio of UAH Sen slope to NRH IAV in yr⁻¹. `UP` and `DOWN` denote significant increasing and decreasing trends, respectively; `NS` denotes a nonsignificant trend. TP, FN, FP and TN denote the four joint categories based on significant increases in OUH and UAH. Conditional miss rate is FN / (TP + FN). Columns named `*_percent` are percentages (0–100); shares, fractions and probabilities are expressed on a 0–1 scale. City IDs identify the study units. Global results include all 9,713 cities; regional statistics include the 9,712 cities assigned to the 43 identified IPCC regions. The remaining city has an `Unknown` region. A blank retention entry for the baseline configuration is not applicable. Model coefficient p values reported as zero reflect numerical precision, not exact mathematical zero.

## Installation

Python 3.10 or newer is recommended. From the repository root, run:

```bash
python -m pip install -r requirements.txt
```

## Generate figures

The scripts read the CSV files directly and export PDF and PNG files. To generate the statistical panels using the supplied result tables:

```bash
python code/01_plot_joint_trend_classification.py --statistics-only
python code/02_plot_uah_magnitude_distribution.py --statistics-only
python code/03_plot_missed_detection_mechanisms.py
python code/04_plot_regional_missed_detection.py --statistics-only
```

To include the spatial panels, provide the study-city coordinates and the vector boundary layers used for mapping. The coordinates CSV must contain `city_id`, `longitude` and `latitude` with one row per study city; coordinates must be in WGS84 decimal degrees and match the source city IDs. The IPCC boundary layer must include a field containing the regional names used in Data 09. Vector layers must have a defined coordinate reference system. Example commands (replace paths and field names as needed):

```bash
python code/01_plot_joint_trend_classification.py --coordinates city_coordinates.csv --world world.geojson
python code/02_plot_uah_magnitude_distribution.py --coordinates city_coordinates.csv --world world.geojson
python code/04_plot_regional_missed_detection.py --coordinates city_coordinates.csv --world world.geojson --regions ipcc_regions.geojson --region-key IPCC_region
```

The full spatial panels require the external map inputs listed above. The figure scripts visualize processed results and do not perform upstream NRH construction, trend testing, model fitting or data reconstruction. Fig. 3D evaluates the supplied standardized regression coefficients, holding the other predictor at zero. The cross-validation AUC displayed in Fig. 3D is the out-of-fold value in Data 08.

## Input data sources

- GloUTCI-M (original release): https://doi.org/10.5281/zenodo.8310513
- GloUTCI-M (extension): https://doi.org/10.5281/zenodo.23656389
- Global Urban Boundary: https://www.scl.hku.hk/data
- IPCC AR6 reference regions: https://github.com/IPCC-WG1/Atlas/tree/devel/reference-regions

## Citation

Please cite the associated article when using these results or scripts. Article bibliographic details should follow the published version.
