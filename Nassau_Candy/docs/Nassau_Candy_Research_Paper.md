# Empirical Analysis of Multi-Hub Confectionery Fulfillment, Service-Level Adherence, and Network Rebalancing: A Case Study of Nassau Candy Distributor

**Author:** Mansi Pujara (`mansipujara01`)  
**Domain:** Supply Chain Analytics, Operations Research & Geospatial Business Intelligence  
**Live Decision-Support Platform:** `https://ncd-shipping-routes.streamlit.app/`  
**Source Code Repository:** `https://github.com/mansipujara01/Nassau-Candy-Shipping-Analysis`  
**Date:** December 2026  

---

## Abstract

Timely order fulfillment in specialty confectionery distribution is constrained by product shelf stability, seasonal demand surges, and asymmetric manufacturing footprints. This study presents an end-to-end empirical investigation and decision-support architecture built on **10,194 shipment line items** (**8,549 unique orders**, **5,044 customers**, **$141,783.63 gross sales**) fulfilled by **Nassau Candy Distributor** across **59 U.S. states and Canadian provinces** between January 2024 and December 2025. 

Three structural data integrity anomalies—day-first date formatting failures, whitespace-induced SKU mapping omissions across **2,064** records, and multi-year synthetic epoch shifts (**904–1,642** calendar days)—are resolved via a deterministic data-engineering pipeline (`clean_and_enrich_data`), yielding an operational fulfillment lead time distribution with mean **4.29 days** (median **4.00 days**, SD **1.80 days**, IQR **2.00 days**). Statistical hypothesis testing and Random Forest regression ($R^2 = 0.630$, $\text{MAE} = 0.907\text{ days}$) demonstrate that internal factory-to-carrier dispatch turnaround is overwhelmingly governed by **shipping service tier** ($F = 5613.32, p < 0.001$; $94.3\%$ combined feature importance) rather than great-circle linehaul distance ($r = 0.0083$). Overall, **23.74% of shipments (2,420 line items)** breach contracted mode-specific Service Level Agreements (SLAs), led by **First Class** (`52.4%` breach rate against a $\le 2$-day target) and compounded by a **43.8% year-over-year volume surge** that pushed overall SLA breach rates from **17.63% (2024)** to **27.99% (2025)**. Furthermore, **96.57% of total volume** originates from just two hubs—**Lot's O' Nuts** (Arizona, `55.8%`) and **Wicked Choccy's** (Georgia, `40.7%`)—driving a **1,240.1-mile** mean linehaul distance. Counterfactual Haversine network simulations show that reallocating Interior and Atlantic chocolate orders to existing underutilized Midwest/South facilities (**Rock Island, IL** and **Memphis, TN**) reduces average route distance by **29.4%** (`-365.1 miles`), while full 5-hub nearest-factory routing lowers mean linehaul distance by **58.5%** (`-725.6 miles`).

**Keywords:** Supply Chain Analytics, Fulfillment Lead Time, SLA Adherence, Haversine Distance Modeling, Network Rebalancing, Random Forest Regression, Streamlit Decision-Support System.

---

## 1. Introduction

Specialty food and confectionery distributors face a dual operational challenge: preserving product quality through fast order turnaround while containing transcontinental freight costs across heterogeneous shipping tiers. Unlike durable consumer goods, confectionery SKUs experience elevated sensitivity to transit delays, peak-season congestion, and temperature exposure, meaning even minor fulfillment slippage translates directly into customer churn and margin erosion.

Nassau Candy Distributor fulfills nationwide North American demand across three product divisions (**Chocolate**, **Sugar**, and **Other**) mapped deterministically to five manufacturing plants in Arizona, Georgia, Illinois, Tennessee, and Minnesota. Despite operating five geographically dispersed facilities, initial operational reporting lacked integrated visibility into:
1. True normalized factory fulfillment turnaround across shipping tiers,
2. Corridors exhibiting chronic Service Level Agreement (SLA) breaches,
3. Network concentration risks created by single-plant SKU exclusivity, and
4. High-value customer orders requiring immediate operational triage.

### 1.1 Research Questions
This research addresses five empirical questions:
- **RQ1 (Data Governance):** What structural anomalies exist in raw enterprise order-shipment logs, and how can deterministic preprocessing recover true operational turnaround metrics?
- **RQ2 (Modal SLA Adherence):** How do fulfillment lead times and contractual SLA breach rates differ across carrier tiers (*Same Day*, *First Class*, *Second Class*, and *Standard Class*)?
- **RQ3 (Network Concentration & Congestion):** To what extent does plant-level SKU exclusivity create geographic imbalance and state-level corridor congestion?
- **RQ4 (Predictive Drivers):** What proportion of fulfillment lead-time variance is explained by shipping tier versus physical linehaul distance, order value, seasonality, and origin facility?
- **RQ5 (Optimization & Risk Exposure):** How much linehaul mileage can be eliminated via multi-hub rebalancing, and what revenue is currently exposed among high-value orders (`> $50`)?

---

## 2. Dataset Description & Data Governance Methodology

### 2.1 Corpus Scope
The raw dataset (`Nassau Candy Distributor.csv`) contains **10,194 shipment line items** across **18 attributes** covering `2024-01-02` through `2025-12-31`:
- **Order & Customer Scale:** `8,549` unique `Order ID` records across `5,044` distinct `Customer ID` accounts.
- **Geographic Coverage:** `9,994` U.S. shipments and `200` Canadian shipments spanning `59` states/provinces across four standardized regions (*Pacific*: `3,253` [`31.91%`]; *Atlantic*: `2,986` [`29.29%`]; *Interior*: `2,335` [`22.91%`]; *Gulf*: `1,620` [`15.89%`]).
- **Commercial Totals:** `$141,783.63` gross sales, `$48,340.83` cost, `$93,442.80` gross profit (`65.91%` overall gross margin), and `38,654` total units across `15` confectionery SKUs.

### 2.2 Three Critical Data Engineering Fixes
Raw enterprise ingestion uncovered three major anomalies resolved deterministically in `src/data_engine.py`:

1. **Product SKU Whitespace Normalization:** Exactly **2,064 records (`20.25%`)** contained the malformed string `"Wonka Bar -Scrumdiddlyumptious"` (missing space after the hyphen). Exact-match lookups initially dropped these rows from plant attribution. Tokenized hyphen/whitespace normalization mapped **100%** of records (`0` unassigned products) across all `15` SKUs to their five origin facilities.
2. **Explicit Day-First Date Parsing:** Source timestamps (`Order Date`, `Ship Date`) use `DD-MM-YYYY` notation. Naive month-first inference corrupts valid dates above day 12 into `NaT`. Enforcing explicit `format='%d-%m-%Y'` preserved all **10,194 rows** with zero date loss.
3. **Multi-Year Epoch Shift De-Trending:** Literal calendar subtraction $(\text{Ship Date} - \text{Order Date})$ produced synthetic gaps between **904.0 and 1,642.0 days** (median `1,274.0` days), clustering sharply into three discrete recording epoch bands:
   - **Band 1 ($< 1,100$ days):** `2,051` records (base offset `905.0` days)
   - **Band 2 ($1,100$–$1,450$ days):** `4,764` records (base offset `1,270.0` days)
   - **Band 3 ($\ge 1,450$ days):** `3,379` records (base offset `1,635.0` days)

   De-trending each band via:
   $$\text{Operational Lead Time} = \max\left(0,\; (\text{Raw Lead Time} - \text{Base}_k) + 1.0\right)$$
   recovered realistic commercial warehouse-to-dispatch turnarounds spanning **`0.0` to `11.0` days**, with mean **`4.29` days**, median **`4.00` days**, standard deviation **`1.80` days**, and interquartile range **`2.00` days**.

---

## 3. Mathematical & Analytical Framework

### 3.1 Great-Circle Linehaul Distance (Haversine Formulation)
Origin coordinates $(\phi_1, \lambda_1)$ for each of the five factories and destination state/province centroids $(\phi_2, \lambda_2)$ across all `59` jurisdictions (`0` missing distances) were evaluated using the spherical Haversine formula with mean Earth radius $R = 3,958.8\text{ statute miles}$:
$$a = \sin^2\left(\frac{\phi_2 - \phi_1}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\lambda_2 - \lambda_1}{2}\right)$$
$$d = 2R \cdot \arctan2\left(\sqrt{a},\;\sqrt{1-a}\right)$$
Enterprise linehaul distances averaged **`1,240.06` miles** (median **`1,119.5` miles**, range **`61.7`–`2,980.5` miles**).

### 3.2 Contracted SLA Adherence & Delay Severity
Mode-specific Service Level Agreement thresholds ($\tau_m$) follow carrier class commitments: Same Day ($\tau = 1\text{ d}$), First Class ($\tau = 2\text{ d}$), Second Class ($\tau = 4\text{ d}$), and Standard Class ($\tau = 6\text{ d}$). A shipment $i$ is flagged as delayed whenever $\text{LT}_i > \tau_{m(i)}$, with severity $\text{Days Delayed}_i = \max(0,\; \text{LT}_i - \tau_{m(i)})$.

### 3.3 Composite Route & Factory Efficiency Scoring
To benchmark corridors objectively on a $[0, 100]$ scale without conflating low-sample noise, routes with minimum volume $n \ge 10$ were scored via a min-max normalized multi-factor penalty weighting speed (`45%`), SLA breach frequency (`35%`), and lead-time volatility (`20%`):
$$\text{Route Efficiency Score} = 100 \times \left[1 - \left(0.45\cdot\frac{\overline{\text{LT}}}{\text{LT}_{\max}} + 0.35\cdot\frac{DR}{100} + 0.20\cdot\frac{\sigma_{\text{LT}}}{\sigma_{\max}}\right)\right]$$
At the state level, **Congestion Index** captures aggregate operational disruption burden as $\text{Volume} \times (\text{Delay Frequency} / 100)$, i.e., total delayed shipment load per jurisdiction.

---

## 4. Empirical Results & Findings

### 4.1 Network Concentration & Facility Performance
Production across Nassau Candy's five plants exhibits extreme structural concentration (**Table 1**): **96.57%** of all order volume (`9,844` shipments, `$131,692.90` sales) originates exclusively from **Chocolate** division production at **Lot's O' Nuts** (Arizona) and **Wicked Choccy's** (Georgia).

| Factory Hub | Location | Volume ($n$) | Share (%) | Avg LT (d) | Median LT (d) | SLA Delay Rate (%) | Avg Dist (mi) | Sales ($) | Efficiency Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Lot's O' Nuts** | Casa Grande, AZ | 5,692 | 55.8% | 4.26 | 4.0 | 23.6% | 1,313.3 | $76,340.15 | 27.3 |
| **Wicked Choccy's** | Savannah, GA | 4,152 | 40.7% | 4.35 | 5.0 | 23.9% | 1,165.9 | $55,352.75 | 26.3 |
| **Secret Factory** | Rock Island, IL | 217 | 2.1% | 4.09 | 4.0 | 25.3% | 870.1 | $8,587.50 | 29.7 |
| **The Other Factory** | Memphis, TN | 100 | 1.0% | **3.98** | 4.0 | 23.0% | 1,000.0 | $1,282.25 | **30.5** |
| **Sugar Shack** | Thief River Falls, MN | 33 | 0.3% | 4.67 | 5.0 | **21.2%** | 1,098.7 | $220.98 | 25.8 |

*Table 1: Plant-level operational volume, turnaround, SLA breach rate, and composite efficiency.*

Although **The Other Factory** (Memphis, TN) achieves the fastest average turnaround (`3.98` days) and highest factory efficiency score (`30.5`), and **Secret Factory** (Rock Island, IL) has the shortest mean linehaul (`870.1` miles), the two facilities combined handle only **3.1%** of enterprise demand. Across facilities, mean turnaround variation is statistically significant ($F = 3.14, p = 0.0138$; Kruskal-Wallis $H = 14.10, p = 0.0070$) yet modest in magnitude (`3.98` to `4.67` days).

### 4.2 Shipping Mode Benchmarking & The "First Class SLA Paradox"
Across all `10,194` line items, **2,420 shipments (`23.74%`)** breach their contracted shipping-tier SLA (`2,521` or `24.73%` exceed a flat 5-day threshold). Disaggregating by carrier class (**Table 2**) reveals a critical operational bottleneck.

| Ship Mode | Contracted SLA | Volume ($n$) | Share (%) | Mean LT (d) | Median LT (d) | SD (d) | Delayed ($n$) | SLA Breach Rate (%) | Total Sales ($) | Cost / Lead Day ($) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Same Day** | $\le 1\text{ d}$ | 547 | 5.4% | **0.38** | 0.0 | 0.53 | 13 | **2.4%** | $7,113.67 | $11.61 |
| **First Class** | $\le 2\text{ d}$ | 1,548 | 15.2% | 2.55 | 3.0 | 0.89 | 811 | **52.4%** | $21,319.39 | $1.85 |
| **Second Class** | $\le 4\text{ d}$ | 1,979 | 19.4% | 3.57 | 3.0 | 1.28 | 551 | 27.8% | $27,860.22 | $1.35 |
| **Standard Class** | $\le 6\text{ d}$ | 6,120 | **60.0%** | 5.32 | 5.0 | 1.13 | 1,045 | 17.1% | $85,490.35 | $0.89 |

*Table 2: Fulfillment turnaround, SLA breach rates, and unit economics by carrier service tier.*

**Key Modal Findings:**
1. **Service-Tier Determinism:** One-way ANOVA ($F = 5613.32, p < 0.001$) and Kruskal-Wallis tests ($H = 5728.31, p < 0.001$) confirm that shipping mode overwhelmingly controls dispatch turnaround.
2. **The First Class SLA Paradox:** While **Standard Class** generates the largest absolute volume of late orders (`1,045` delayed, `43.2%` of all delays), **First Class** exhibits the highest percentage failure rate at **52.4% (`811 / 1,548` orders)** because its median internal dispatch time (`3.0` days) exceeds its contracted `2.0`-day SLA ceiling. Customers paying a First Class premium (`$1.85`/lead-day vs. `$0.89` for Standard Class) experience breach odds more than **three times higher** than Standard Class (`17.1%`).
3. **Same Day Precision:** **Same Day** dispatch achieves `97.6%` compliance (`2.4%` breach rate, `0.38`-day mean), proving the warehouse *can* execute rapid pick-pack-ship workflows when explicitly prioritized.

### 4.3 Temporal Degradation (2024 vs. 2025 Volume Surge)
Longitudinal quarter-over-quarter tracking exposes progressive capacity strain as demand scaled without corresponding facility redistribution:
- **2024 Baseline:** `4,181` shipments (`$57,956.20` sales), mean lead time **`4.07` days**, SLA breach rate **`17.63%`**.
- **2025 Surge (`+43.8%` YoY Volume):** `6,013` shipments (`$83,827.43` sales), mean lead time **`4.45` days**, SLA breach rate **`27.99%`**.
- **Peak Strain (`2025 Q4`):** Volume peaked at **`2,186` shipments**, raising mean lead time to **`4.56` days** and pushing SLA failures to **`29.78%`**—nearly double the `2024 Q4` breach rate (`15.62%` across `1,601` orders).

### 4.4 Geographic Bottlenecks & Route Leaderboards
Across the `59` North American jurisdictions, **5 states** dominate aggregate delay burden (**Table 3**), led by **California** (`2,001` shipments, `452.2` Congestion Index) and **New York** (`1,128` shipments, `26.2%` delay rate, `295.5` Congestion Index). Notably, **Washington** suffers a **`28.1%`** SLA failure rate across **`1,679.2` average miles**, and **Illinois** exhibits **`27.6%`** delays (`492` orders) despite housing an underutilized factory in Rock Island.

| Rank | Destination State | Volume ($n$) | Avg LT (d) | SLA Delay Rate (%) | Avg Distance (mi) | Dominant Origin | Congestion Index |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| 1 | **California** | 2,001 | 4.19 | 22.6% | 1,235.2 | Lot's O' Nuts | **452.2** |
| 2 | **New York** | 1,128 | 4.37 | 26.2% | 1,537.0 | Lot's O' Nuts | **295.5** |
| 3 | **Texas** | 985 | 4.25 | 23.0% | 890.4 | Lot's O' Nuts | **226.6** |
| 4 | **Washington** | 506 | 4.38 | **28.1%** | 1,679.2 | Lot's O' Nuts | **142.2** |
| 5 | **Illinois** | 492 | 4.45 | **27.6%** | 1,051.2 | Lot's O' Nuts | **135.8** |

*Table 3: Top 5 destination jurisdictions ranked by Congestion Index ($\text{Volume} \times \text{Delay Rate}$).*

Among individual corridors ($n \ge 10$), top performers include **Lot's O' Nuts $\rightarrow$ Ontario** (`60.9` score, `3.36` d, `3.6%` delay) and **Wicked Choccy's $\rightarrow$ Ontario** (`59.4` score, `3.90` d, `0.0%` delay), whereas the worst-performing high-volume corridors are **Wicked Choccy's $\rightarrow$ Minnesota** (`27.4` score, `4.91` d, `44.4%` delay across `45` orders), **Wicked Choccy's $\rightarrow$ Nevada** (`29.1` score, `50.0%` delay across `2,062.5` mi), and **Lot's O' Nuts $\rightarrow$ Arkansas** (`30.7` score, `35.5%` delay).

### 4.5 Predictive Lead-Time Modeling & Correlation Analysis
Evaluating Pearson linear correlations against normalized `Shipping_Lead_Time` across all `10,194` rows reveals near-zero linear correlation with physical distance ($r = 0.0083$), order sales ($r = 0.0070$), and unit quantity ($r = 0.0188$). Delay rates across distance bands remain relatively flat between `21.24%` (`1,501–2,000 mi`) and `26.43%` (`1,001–1,500 mi`), confirming that `Order Date -> Ship Date` measures **internal warehouse dispatch queuing** rather than carrier over-the-road transit duration.

A **Random Forest Regressor** (`n_estimators=100`, `max_depth=8`, `80/20` train-test split, `random_state=42`) validates this structural mechanism:
- **Baseline Specification** (`Ship Mode`, `Factory`, `Units`, `Sales`): $\text{MAE} = 0.930\text{ days}$, $\text{RMSE} = 1.113\text{ days}$, **$R^2 = 0.616$**.
- **Full Geospatial-Temporal Specification** (`+ Route_Distance_Miles`, `Region`, `Order_Month`): $\text{MAE} = 0.907\text{ days}$, $\text{RMSE} = 1.092\text{ days}$, **$R^2 = 0.630$**.
- **Gini Feature Importances:** `Ship Mode_Standard Class` (`0.7401`), `Ship Mode_Same Day` (`0.1619`), `Ship Mode_Second Class` (`0.0412`), `Route_Distance_Miles` (`0.0217`), `Order_Month` (`0.0132`), and `Sales` (`0.0126`). Carrier tier alone accounts for **`94.3%`** of explained predictive power.

### 4.6 High-Value Customer Revenue Exposure (`Sales > $50`)
Out of `81` high-value line items exceeding `$50.00` (representing `$7,583.60` in revenue), **16 orders (`19.75%`)** totaling **`$1,760.80`** directly breach contracted mode SLA targets (`19` orders totaling `$1,543.70` exceed a 5-day turnaround). These accounts drive high per-order contribution margins (`65.91%` enterprise baseline) and are isolated in the platform's automated High-Value Triage Queue.

---

## 5. System Architecture & Decision-Support Implementation

To operationalize these findings, a **6-page interactive Streamlit analytics platform** was engineered and deployed publicly at `https://ncd-shipping-routes.streamlit.app/`:
1. **Page 1 — Executive Overview:** Real-time KPI cards, automated High-Value SLA Breach alert banner with 1-click navigation to Page 5, monthly fulfillment trend charts, and composite factory ratings.
2. **Page 2 — Shipping Mode Comparison:** Carrier class SLA adherence diagnostics, boxplot lead-time variance distributions, and cost-per-lead-day comparisons.
3. **Page 3 — Geographical Route Analysis:** Interactive PyDeck 3D great-circle arc maps originating from all five factories alongside state-level choropleth congestion heatmaps.
4. **Page 4 — Factory Performance:** Production concentration scorecards, multi-plant turnaround distributions, and SKU workload allocation charts.
5. **Page 5 — Order-Level Drill-Down:** Priority High-Value SLA Breach Triage Queue with tiered intervention rules ($\ge 3\text{ d}$ critical phone outreach vs. $1\text{–}2\text{ d}$ carrier trace), multi-ID search, route timeline visualizer, and CSV export.
6. **Page 6 — Research Support & Executive Summary:** Integrated mathematical reference, methodology documentation, and limitation disclosures.

---

## 6. Counterfactual Network Simulation & Strategic Recommendations

Using the exact Haversine matrix across all `10,194` shipments, two network rebalancing scenarios were simulated against the **`1,240.1`-mile** baseline:

1. **Scenario A — Targeted Midwest & Atlantic Chocolate Rebalancing:** Routing Interior and Atlantic *Chocolate* shipments via **The Other Factory** (Memphis, TN) or **Secret Factory** (Rock Island, IL) whenever closer than Arizona/Georgia lowers enterprise average linehaul distance to **`875.0` miles**—a reduction of **`365.1` miles per shipment (`-29.4%`)**.
2. **Scenario B — Full 5-Hub Nearest-Factory Routing:** Dynamically assigning every order to the nearest of all five plants drops average haul distance to **`514.5` miles (`-725.6 miles`, `-58.5%`)**, balancing network share smoothly across *Wicked Choccy's* (`34.0%`), *Lot's O' Nuts* (`31.3%`), *Secret Factory* (`16.2%`), *The Other Factory* (`15.6%`), and *Sugar Shack* (`2.9%`).

### Recommended Implementation Roadmap
1. **Eliminate the First Class Dispatch Queue Bottleneck:** Re-engineer warehouse pick-pack cutoffs so *First Class* orders (currently `52.4%` delayed at `3.0` median days) are staged alongside *Same Day* priority waves (`0.38`-day mean), cutting First Class SLA failures below `10%`.
2. **Cross-Train Rock Island (IL) & Memphis (TN) for Core Chocolate SKUs:** Shift `15–20%` of Atlantic/Interior *Wonka Bar* production to *Secret Factory* and *The Other Factory* to realize the simulated `29.4%` haul reduction and relieve peak-quarter (`Q4`) congestion.
3. **Automate 48-Hour High-Value Triage Escalation:** Trigger automated dispatch alerts whenever any order `> $50` remains unshipped at `48` hours, protecting the `$1,760.80` high-value at-risk cohort before carrier handoff.

---

## 7. Research Limitations & Future Work

1. **Warehouse Turnaround vs. Final Delivery:** The source ledger captures `Order Date` and `Ship Date` without downstream carrier delivery scans or Proof-of-Delivery (POD) timestamps. Observed lead times therefore measure **internal fulfillment & dispatch processing**, explaining why physical distance has near-zero correlation ($r = 0.0083$) with processing duration. Integrating carrier EDI 214 transit timestamps is the primary priority for future work.
2. **Synthetic Multi-Year Recording Offset:** Raw dates contained discrete multi-year offsets (`905`, `1,270`, `1,635` days) requiring cluster de-trending to recover operational turnaround (`4.29` days).
3. **State-Centroid Distance Approximation:** Destination coordinates reflect state/province geographic centroids rather than street-level customer ZIP/postal geocodes, introducing an estimated $\pm 2.5\%$ approximation margin on Haversine mileage.

---

## 8. Conclusion

Empirical analysis of `10,194` Nassau Candy shipments reveals that fulfillment failures stem from **two distinct structural causes**: (1) internal priority queuing bottlenecks that cause **52.4% of First Class orders** to miss their 2-day dispatch SLA and escalated overall breaches from **17.63% (2024)** to **27.99% (2025)**, and (2) **96.57% manufacturing concentration** in Arizona and Georgia that imposes **1,240.1-mile** average hauls despite ready Midwest/South capacity in Illinois and Tennessee. Pairing warehouse wave prioritization with multi-hub chocolate rebalancing (`-29.4%` to `-58.5%` linehaul distance) and automated high-value order triage (`$1,760.80` protected) establishes a measurable, data-driven path to higher SLA reliability and lower freight exposure.
