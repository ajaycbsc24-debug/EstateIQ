
# EstateIQ — Dubai Real Estate Exploratory Data Analysis

## 1. Project Overview

EstateIQ is an AI-powered Dubai real estate intelligence platform.

This phase explores Dubai property transaction data using Python, Pandas, Matplotlib and Seaborn.

The objective is to understand property prices, property types, geographical distribution, transaction patterns and data quality.

## 2. Dataset Overview

| Metric | Value |
|---|---:|
| Total records | 500 |
| Total columns | 39 |
| Earliest transaction | 2021-01-03 |
| Latest transaction | 2026-11-27 |
| Missing cells | 1,998 |
| Duplicate transaction IDs | 0 |

## 3. Data Quality Analysis

- 1,998 missing cells were identified.
- No duplicate transaction IDs were found.
- No invalid transaction dates were detected.
- Missing values were retained for further investigation.
- No records were removed during EDA.

Missing values in plot-related fields may reflect property types where plot information is not applicable.

## 4. Property Market Analysis

### Property Types

| Property Type | Transactions |
|---|---:|
| Apartment | 332 |
| Villa | 117 |
| Hotel Apartment | 13 |
| Townhouse | 12 |
| Residential Plot | 8 |
| Commercial Plot | 6 |
| Office | 6 |
| Mixed Use Land | 4 |
| Shop | 1 |
| Industrial Land | 1 |

Apartments represent the largest category in this dataset.

### Property Categories

- Residential: 482 (96.4%)
- Commercial: 18 (3.6%)

### Completion Status

- Off-plan: 306 (61.2%)
- Ready: 194 (38.8%)

### Sale Market

- Primary: 324 (64.8%)
- Secondary: 176 (35.2%)

## 5. Property Price Analysis

| Metric | Value |
|---|---:|
| Average property price | AED 4,136,832.22 |
| Median property price | AED 1,691,594 |
| Minimum property price | AED 175,000 |
| Maximum property price | AED 508,000,000 |
| Average price per sqm | AED 17,294.24 |

The average property price is considerably higher than the median.

This indicates a right-skewed price distribution, potentially influenced by high-value properties.

## 6. Geographical Analysis

### Top Districts by Transaction Count

1. Jumeirah Village Circle — 44
2. Business Bay — 37
3. Dubai Hills Estate — 20
4. Downtown Dubai — 18
5. Dubai Marina — 17

### District Price Findings

- Palm Jumeirah has the highest average property price among districts with at least three transactions in this sample.
- Nad Al Sheba Gardens has the highest median property price among qualifying districts.
- Dubai Design District has the highest average price per sqm among qualifying districts.

These findings are based on small and varying district sample sizes.

## 7. Completion Status and Sale Market Comparison

### Completion Status

| Status | Average Price | Median Price |
|---|---:|---:|
| Off-plan | AED 2.34M | AED 1.61M |
| Ready | AED 6.97M | AED 1.85M |

### Sale Market

| Market | Average Price | Median Price |
|---|---:|---:|
| Primary | AED 2.84M | AED 1.52M |
| Secondary | AED 6.52M | AED 2.13M |

Average prices are more affected by expensive transactions than median prices.

These comparisons do not establish causal relationships.

## 8. Price Validation Analysis

| Validation Status | Transactions |
|---|---:|
| Matched | 467 |
| Mismatch | 33 |

Mismatch severity:

| Severity | Transactions |
|---|---:|
| Minor | 20 |
| Moderate | 7 |
| Critical | 4 |
| High | 2 |

Validation mismatches require further investigation. They should not automatically be interpreted as fraudulent transactions.

## 9. Transaction Date Analysis

- Transactions cover January 2021 to November 2026.
- Each month from January 2021 through August 2026 contains exactly seven records.
- September through November 2026 contain eight records each.

This unusually regular distribution may indicate a balanced or constructed sample.

Therefore, monthly counts should not be interpreted as actual Dubai market transaction volumes or market growth.

## 10. Visualizations

All visualizations are stored in `reports/figures/`.

1. property_price_distribution.png
2. property_price_by_type.png
3. transactions_by_property_type.png
4. transactions_by_completion_status.png
5. transactions_by_sale_market.png
6. average_property_price_by_district.png
7. average_price_per_sqm_by_district.png
8. monthly_transaction_trend.png
9. median_property_price_by_district.png
10. transactions_by_property_category.png
11. property_price_by_completion_status.png
12. property_price_by_sale_market.png
13. average_property_price_by_type.png
14. transactions_by_year.png
15. price_validation_status.png
16. price_mismatch_severity.png

## 11. Key Business Insights

1. Apartments dominate the transaction sample.
2. Residential properties account for most records.
3. Ready properties have a higher average transaction price than off-plan properties.
4. Secondary market transactions have a higher median price than primary market transactions.
5. District rankings differ depending on whether average price, median price or price per sqm is measured.
6. High-value properties significantly influence average prices.
7. Price validation flags identify transactions requiring further review.

## 12. Limitations

- The dataset contains only 500 records.
- The sample may not represent the entire Dubai real estate market.
- Some districts have very small transaction counts.
- Missing values exist in several columns.
- The monthly distribution is unusually regular.
- Observed price differences do not prove causation.

## 13. Conclusion

The EDA phase established an understanding of the dataset's structure, quality, property categories, transaction prices and geographical distribution.

The findings provide a foundation for subsequent feature engineering, statistical analysis and machine learning development.

**EstateIQ Phase 5.2 — Exploratory Data Analysis completed.**
