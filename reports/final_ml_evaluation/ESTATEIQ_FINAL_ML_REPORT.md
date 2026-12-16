# EstateIQ — Final Machine Learning Report

**Project:** EstateIQ — Dubai Real Estate Intelligence Platform

**Report generated:** 2026-12-17 01:30:07

---

## 1. Project Overview

EstateIQ is a data-driven real estate intelligence project
focused on analysing Dubai property transaction data and
developing machine learning models for property price prediction.

Stage 5 covered:

- Exploratory Data Analysis
- Data quality investigation
- Feature engineering
- Feature relationship analysis
- Feature selection
- ML preprocessing
- Regression model training
- Model diagnostics
- Model comparison
- Cross-validation
- Extreme transaction investigation
- Final model evaluation

## 2. Dataset Overview

| Metric | Result |
|---|---:|
| Records | 500 |
| Columns | 47 |
| Missing cells | 1998 |
| Transaction ID column | transaction_hash_id |
| Duplicate transaction IDs | 0 |
| Mean property price | AED 4,136,832.22 |
| Median property price | AED 1,691,594.00 |
| Minimum property price | AED 175,000.00 |
| Maximum property price | AED 508,000,000.00 |

All 500 transaction records were retained.

Missing values were handled using preprocessing pipelines
rather than deleting incomplete records.

## 3. Feature Engineering

Additional features created:

- Transaction year
- Transaction month
- Transaction quarter
- Transaction day
- Area category
- Bedroom category
- Market segment
- Completion category

The prediction target is `amount_aed`.

The baseline model uses 12 source predictors:
7 numerical and 5 categorical.

Price-derived fields were excluded to reduce target leakage.

## 4. Machine Learning Models

Models evaluated:

- Dummy Regressor
- Random Forest Regressor
- Extra Trees Regressor
- Gradient Boosting Regressor

### Original model comparison

| model             |          MAE_AED |    RMSE_AED |   R2_Score |
|:------------------|-----------------:|------------:|-----------:|
| Extra Trees       | 892869           | 3.01178e+06 |   -2.2978  |
| Random Forest     |      1.35168e+06 | 6.02723e+06 |  -12.2073  |
| Gradient Boosting |      1.85122e+06 | 6.7194e+06  |  -15.4149  |
| Dummy Regressor   |      2.94459e+06 | 3.14319e+06 |   -2.59186 |

### Stratified model comparison

| Model             |     MAE_AED |    RMSE_AED |    R2_Score |
|:------------------|------------:|------------:|------------:|
| Random Forest     | 1.80167e+06 | 7.8099e+06  |  0.551231   |
| Extra Trees       | 1.83312e+06 | 1.15692e+07 |  0.0152263  |
| Gradient Boosting | 2.65464e+06 | 1.098e+07   |  0.11297    |
| Dummy Regressor   | 3.74999e+06 | 1.16758e+07 | -0.00301325 |

### Model improvement comparison

| Model                  |     MAE_AED |    RMSE_AED |   R2_Score |
|:-----------------------|------------:|------------:|-----------:|
| Baseline Random Forest | 1.80167e+06 | 7.8099e+06  |   0.551231 |
| Tuned Random Forest    | 2.64066e+06 | 1.09747e+07 |   0.11383  |

### Reliable cross-validation comparison

| Model             |   Mean_CV_MAE |     MAE_Std |   Mean_CV_RMSE |    RMSE_Std |   Mean_CV_R2 |   R2_Std |
|:------------------|--------------:|------------:|---------------:|------------:|-------------:|---------:|
| Random Forest     |   6.82405e+06 | 5.47735e+06 |    3.4252e+07  | 2.53679e+07 |      -53.92  |  64.9181 |
| Gradient Boosting |   8.99458e+06 | 9.16607e+06 |    4.2867e+07  | 3.99197e+07 |     -121.069 | 159.127  |
| Extra Trees       |   9.44105e+06 | 9.12485e+06 |    4.74983e+07 | 4.00298e+07 |     -170.78  | 208.921  |

## 5. Final Reliable Validation

The reliable validation workflow uses a Scikit-learn Pipeline
that includes preprocessing and the estimator.

Preprocessing is fitted separately inside each cross-validation
training fold.

Five-fold stratified cross-validation was used on the
400-record training portion.

### Final validation summary

| Selected_Model   |   Training_Records |   Testing_Records |   CV_Mean_MAE |   CV_MAE_Std |   CV_Mean_RMSE |   CV_Mean_R2 |   Holdout_MAE |   Holdout_RMSE |   Holdout_R2 |
|:-----------------|-------------------:|------------------:|--------------:|-------------:|---------------:|-------------:|--------------:|---------------:|-------------:|
| Random Forest    |                400 |               100 |   6.82405e+06 |  5.47735e+06 |     3.4252e+07 |       -53.92 |   1.82785e+06 |    8.04161e+06 |     0.524207 |

The holdout evaluation uses 100 records.

This holdout is not a completely independent external test
because it has been examined during earlier experiments.

## 6. Feature Importance

The stratified Random Forest feature importance results
are shown below.

| Feature                                            |   Importance |
|:---------------------------------------------------|-------------:|
| categorical__district_name_en_Naia Island          |   0.229649   |
| numerical__longitude                               |   0.142428   |
| categorical__property_type_commercial_plot         |   0.138714   |
| categorical__district_name_en_Palm Jumeirah        |   0.107876   |
| numerical__transaction_month                       |   0.0666783  |
| numerical__built_up_area_sqm                       |   0.0628602  |
| numerical__transaction_year                        |   0.0473117  |
| categorical__district_name_en_The Wilds            |   0.0440469  |
| numerical__latitude                                |   0.0421285  |
| categorical__district_name_en_Jumeirah Bay Islands |   0.0310149  |
| categorical__sale_market_secondary                 |   0.0171612  |
| categorical__property_category_commercial          |   0.016966   |
| categorical__sale_market_primary                   |   0.0104121  |
| numerical__bedrooms                                |   0.00987904 |
| numerical__balcony_area_sqm                        |   0.0062429  |
| categorical__property_category_residential         |   0.0059281  |
| categorical__property_type_industrial_land         |   0.00526344 |
| categorical__property_type_apartment               |   0.00383183 |
| categorical__property_type_mixed_use_land          |   0.00269985 |
| categorical__district_name_en_Umm Al Sheif         |   0.00239295 |

Feature importance describes how the fitted model uses features.
It does not prove that a feature causes property prices to change.

Sparse district and property categories require caution.

## 7. Prediction Error Analysis

### Error by price band

| Price_Band   |   Transactions |   Mean_Actual_Price |   Mean_Predicted_Price |              MAE |   Median_Absolute_Error |   Mean_Percentage_Error |
|:-------------|---------------:|--------------------:|-----------------------:|-----------------:|------------------------:|------------------------:|
| Budget       |             26 |    775777           |       946674           | 251277           |        122403           |                 33.0276 |
| Mid-range    |             50 |         1.8445e+06  |            2.51512e+06 | 939438           |        373922           |                 51.121  |
| Premium      |             20 |         4.68912e+06 |            4.37774e+06 |      1.559e+06   |        789728           |                 27.6481 |
| Luxury       |              3 |         1.31029e+07 |            1.36159e+07 |      8.01222e+06 |             9.91073e+06 |                 68.6527 |
| Ultra-luxury |              1 |         1.17e+08    |            4.55547e+07 |      7.14453e+07 |             7.14453e+07 |                 61.0643 |

Luxury and ultra-luxury groups contain very few test records.
Their metrics should be treated as exploratory.

## 8. Extreme Transaction Investigation

The dataset contains 20 transactions above AED 10 million.

The maximum transaction is AED 508 million, recorded as
a commercial plot in Palm Jumeirah.

A high transaction price alone is not evidence of incorrect data.

All records were retained.

### High-value transactions

|   amount_aed | property_type    | property_category   | district_name_en                    |   bedrooms |   built_up_area_sqm |   plot_area_sqm | completion_status   | sale_market   |   transaction_year |
|-------------:|:-----------------|:--------------------|:------------------------------------|-----------:|--------------------:|----------------:|:--------------------|:--------------|-------------------:|
|  5.08e+08    | commercial_plot  | commercial          | Palm Jumeirah                       |        nan |              nan    |        31712    | ready               | secondary     |               2021 |
|  1.41206e+08 | mixed_use_land   | commercial          | Naia Island                         |        nan |              nan    |         2186.41 | ready               | primary       |               2026 |
|  1.17e+08    | villa            | residential         | Palm Jumeirah                       |        nan |              nan    |         1127.32 | ready               | secondary     |               2026 |
|  4.95641e+07 | residential_plot | residential         | The Wilds                           |        nan |              nan    |       240901    | ready               | primary       |               2021 |
|  4e+07       | mixed_use_land   | commercial          | Jumeirah Bay Islands                |        nan |              nan    |         1622.74 | ready               | secondary     |               2021 |
|  2.5988e+07  | villa            | residential         | Palm Jebel Ali                      |          6 |              717.52 |          701.39 | off_plan            | primary       |               2026 |
|  2.01519e+07 | villa            | residential         | The Oasis by Emaar                  |          5 |              957.89 |          973.27 | off_plan            | primary       |               2025 |
|  1.96888e+07 | villa            | residential         | Palm Jebel Ali                      |          6 |              679.68 |          685    | off_plan            | primary       |               2024 |
|  1.81526e+07 | villa            | residential         | Mohammed Bin Rashid City (MBR City) |          5 |             1217.64 |          560.75 | off_plan            | primary       |               2026 |
|  1.622e+07   | villa            | residential         | Nad Al Sheba Gardens                |          5 |              525    |          704.41 | off_plan            | primary       |               2026 |
|  1.6e+07     | villa            | residential         | Dubai Hills Estate                  |        nan |             1717.4  |         1717.47 | ready               | secondary     |               2021 |
|  1.51039e+07 | villa            | residential         | The Oasis by Emaar                  |          5 |              736.01 |          852.83 | off_plan            | primary       |               2025 |
|  1.45e+07    | apartment        | residential         | Downtown Dubai                      |          4 |              283.92 |          nan    | ready               | secondary     |               2026 |
|  1.26e+07    | apartment        | residential         | Za'abeel                            |          2 |              231.13 |          nan    | ready               | primary       |               2026 |
|  1.25e+07    | villa            | residential         | Al Safa                             |        nan |              nan    |         1393.55 | ready               | secondary     |               2025 |
|  1.2e+07     | industrial_land  | commercial          | Dubai Industrial City               |        nan |              nan    |        15429.8  | ready               | secondary     |               2022 |
|  1.2e+07     | villa            | residential         | Nad Al Sheba Gardens                |          5 |              611.37 |          707.26 | off_plan            | secondary     |               2023 |
|  1.2e+07     | villa            | residential         | The Villa                           |          4 |              448.07 |          934.78 | ready               | secondary     |               2024 |
|  1.17648e+07 | villa            | residential         | Umm Al Sheif                        |        nan |              nan    |         1210.71 | ready               | primary       |               2023 |
|  1.08088e+07 | commercial_plot  | commercial          | Dubai Islands                       |        nan |              nan    |         2251.5  | ready               | primary       |               2023 |

### High-value data quality

|   amount_aed | property_type    | district_name_en                    |   built_up_area_sqm |   plot_area_sqm |   latitude |   longitude | transaction_date   |   Missing_Field_Count |
|-------------:|:-----------------|:------------------------------------|--------------------:|----------------:|-----------:|------------:|:-------------------|----------------------:|
|  4e+07       | mixed_use_land   | Jumeirah Bay Islands                |              nan    |         1622.74 |    25.2202 |     55.2339 | 2021-06-28         |                     1 |
|  4.95641e+07 | residential_plot | The Wilds                           |              nan    |       240901    |    25.0765 |     55.3006 | 2021-07-05         |                     1 |
|  5.08e+08    | commercial_plot  | Palm Jumeirah                       |              nan    |        31712    |    25.1243 |     55.1124 | 2021-09-14         |                     1 |
|  1.6e+07     | villa            | Dubai Hills Estate                  |             1717.4  |         1717.47 |    25.1271 |     55.2749 | 2021-12-28         |                     0 |
|  1.2e+07     | industrial_land  | Dubai Industrial City               |              nan    |        15429.8  |    24.8381 |     55.0688 | 2022-11-10         |                     1 |
|  1.08088e+07 | commercial_plot  | Dubai Islands                       |              nan    |         2251.5  |    25.2976 |     55.3098 | 2023-03-23         |                     1 |
|  1.17648e+07 | villa            | Umm Al Sheif                        |              nan    |         1210.71 |    25.1261 |     55.1997 | 2023-04-04         |                     1 |
|  1.2e+07     | villa            | Nad Al Sheba Gardens                |              611.37 |          707.26 |    25.1394 |     55.3098 | 2023-12-28         |                     0 |
|  1.2e+07     | villa            | The Villa                           |              448.07 |          934.78 |    25.0917 |     55.3674 | 2024-01-15         |                     0 |
|  1.96888e+07 | villa            | Palm Jebel Ali                      |              679.68 |          685    |    25.0082 |     54.983  | 2024-01-16         |                     0 |
|  2.01519e+07 | villa            | The Oasis by Emaar                  |              957.89 |          973.27 |    24.9973 |     55.2252 | 2025-04-19         |                     0 |
|  1.51039e+07 | villa            | The Oasis by Emaar                  |              736.01 |          852.83 |    24.9976 |     55.2322 | 2025-05-02         |                     0 |
|  1.25e+07    | villa            | Al Safa                             |              nan    |         1393.55 |    25.1671 |     55.2352 | 2025-07-25         |                     1 |
|  1.41206e+08 | mixed_use_land   | Naia Island                         |              nan    |         2186.41 |    25.1818 |     55.2098 | 2026-01-12         |                     1 |
|  1.26e+07    | apartment        | Za'abeel                            |              231.13 |          nan    |    25.2275 |     55.2915 | 2026-01-21         |                     1 |
|  1.622e+07   | villa            | Nad Al Sheba Gardens                |              525    |          704.41 |    25.1348 |     55.2923 | 2026-01-27         |                     0 |
|  1.81526e+07 | villa            | Mohammed Bin Rashid City (MBR City) |             1217.64 |          560.75 |    25.1307 |     55.3418 | 2026-02-03         |                     0 |
|  2.5988e+07  | villa            | Palm Jebel Ali                      |              717.52 |          701.39 |    25.0058 |     55.0019 | 2026-02-06         |                     0 |
|  1.45e+07    | apartment        | Downtown Dubai                      |              283.92 |          nan    |    25.1955 |     55.2718 | 2026-05-14         |                     1 |
|  1.17e+08    | villa            | Palm Jumeirah                       |              nan    |         1127.32 |    25.1302 |     55.1275 | 2026-08-04         |                     1 |

## 9. Limitations

1. The dataset contains only 500 transactions.
2. Many districts and property types have very few records.
3. Property prices have a strongly right-skewed distribution.
4. Luxury transactions are underrepresented.
5. Some records have missing property attributes.
6. Cross-validation results show substantial instability.
7. The holdout has already been examined in earlier experiments.
8. The dataset should not be assumed to represent the entire Dubai market.

## 10. Final Conclusion

EstateIQ successfully completed an exploratory analysis
and initial machine learning workflow.

Random Forest was selected based on mean cross-validation MAE
among the three models in the reliable validation experiment.

However, cross-validation results were unstable.

The model should be considered experimental rather than
production-ready.

More representative transaction data, especially for rare
districts and expensive property segments, is required before
making reliable real-world property valuation predictions.

## 11. Generated Assets

- `final_dataset_summary.csv`
- `final_model_metrics.csv`
- `model_asset_inventory.csv`
- `stage_5_file_inventory.csv`
- `figure_inventory.csv`

---

**EstateIQ — Stage 5 Final Evaluation**
