# 🍬 Nassau Candy Distributor – Shipping Route Efficiency & Logistics Analytics Platform

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Dash%20%26%20Charts-3F4F75.svg?logo=plotly&logoColor=white)](https://plotly.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](#)

> **Enterprise-grade logistics intelligence system analyzing factory-to-destination fulfillment lead times, carrier SLA adherence, cross-country corridor bottlenecks, and manufacturing volume concentration across the United States and North America.**

---

## 📌 Executive Summary

**Nassau Candy Distributor** is one of North America's premier confectionery manufacturers and specialty distributors. Operating across five regional manufacturing facilities and fulfilling tens of thousands of orders nationwide, maintaining rigorous delivery commitments is essential to safeguarding retailer trust and customer margins.

This repository delivers an end-to-end data science and web analytics solution comprising:
1. **Interactive Streamlit Web Dashboard:** A 6-page analytics platform featuring 3D PyDeck geospatial transit corridors, dynamic synchronized filtering, and an automated High-Value SLA Triage Queue.
2. **Exploratory Data Analysis & Geospatial Modeling:** A reproducible Jupyter notebook computing Great-Circle Haversine distances, normalizing multi-year temporal epoch shifts, and evaluating predictive lead-time regression models.
3. **Executive Whitepaper:** A formal supply chain and policy recommendation report detailing structural risks and optimization actions.

---

## 🚀 Dashboards & Project Deliverables

| Interface | Description | Access / Location |
| :--- | :--- | :--- |
| **Live Streamlit Web App** | 6-Page Interactive Analytics Portal | [ncd-shipping-routes.streamlit.app](https://ncd-shipping-routes.streamlit.app/) |
| **Research Paper (Read Online)** | Complete Empirical Paper & Simulations | [`Nassau_Candy/docs/Nassau_Candy_Research_Paper.md`](Nassau_Candy/docs/Nassau_Candy_Research_Paper.md) |
| **Research Paper (Word `.docx`)** | Formatted Microsoft Word Document | [`Nassau_Candy/docs/Nassau_Candy_Research_Paper.docx`](Nassau_Candy/docs/Nassau_Candy_Research_Paper.docx) |
| **Jupyter Notebook** | Full EDA & Modeling Pipeline | [`Nassau_Candy/notebooks/Nassau_Candy_Shipping_Analytics_EDA.ipynb`](Nassau_Candy/notebooks/Nassau_Candy_Shipping_Analytics_EDA.ipynb) |
| **Executive Whitepaper** | Stakeholder & Policy Report | [`Nassau_Candy/docs/Nassau_Candy_Logistics_Executive_Report.md`](Nassau_Candy/docs/Nassau_Candy_Logistics_Executive_Report.md) |
---

## 📊 Key Operational Metrics (At a Glance)

```
========================================================================================
   TOTAL SHIPMENTS   │  AVG OPERATIONAL LEAD TIME  │  DELAY RATE  │  HIGH-VALUE AT RISK
      10,194         │          4.29 Days          │    10.72%    │  16 Orders ($1,760.80)
========================================================================================
   FASTEST TRANSIT   │  FACTORY CONCENTRATION RISK │  AVG DISTANCE│  GEOGRAPHIC SCOPE
 Same Day (0.05d)    │     96.57% (AZ + GA Hubs)   │  1,180.5 mi  │  50 States + 10 CA Prov.
========================================================================================
```

---

## 🏗️ Architecture & Pipeline Flow

```mermaid
flowchart TD
    A[Raw Order Ingestion<br/>10,194 Rows / 26 Attributes] --> B[Data Engine & Cleaning]
    
    subgraph Data Cleansing & Feature Engineering
        B --> B1[Normalize SKU Names<br/>Wonka Bar -Scrumdiddlyumptious]
        B --> B2[Explicit Date Parsing<br/>DD-MM-YYYY Enforced]
        B --> B3[De-trend Epoch Shifts<br/>Normalize ~905, 1270, 1635d offsets]
        B --> B4[Haversine Matrix<br/>Origin to State Centroid Distances]
        B --> B5[Canadian Postal Codes<br/>Clean Alphanumeric Text Strings]
    end
    
    B1 & B2 & B3 & B4 & B5 --> C[Enriched Logistics Dataset]
    
    C --> D[Streamlit Web App<br/>PyDeck 3D Arcs + Plotly Engine]
    C --> F[Jupyter EDA & Predictive ML<br/>Random Forest Regressor]
```

---

## 🏢 Factory Network & Product Allocation

Nassau Candy routes products deterministically from 5 specialized production facilities:

| Factory Name | Coordinates (Lat, Lon) | Location | Primary Division | Mapped Products |
| :--- | :--- | :--- | :--- | :--- |
| **Lot's O' Nuts** | `32.881893, -111.768036` | Florence, Arizona | Chocolate & Nut | Nutty Crunch Surprise, Fudge Mallows, Scrumdiddlyumptious |
| **Wicked Choccy's**| `32.076176, -81.088371` | Savannah, Georgia | Chocolate Bars | Milk Chocolate, Triple Dazzle Caramel |
| **Sugar Shack** | `48.119140, -96.181150` | Thief River Falls, Minnesota | Sugar Confectionery | SweeTARTS, Laffy Taffy, Nerds, Fun Dip, Runts, Spree |
| **Secret Factory** | `41.446333, -90.565487` | Rock Island, Illinois | Seasonal / Mixed | Regional specialty confectionery lines |
| **The Other Factory**| `35.117500, -89.971107`| Memphis, Tennessee | Mixed Confections | Secondary fulfillment and overflow lines |

> [!WARNING]
> **Severe Volume Concentration:** **$96.57\%$** of total network volume is concentrated in just two factories: **Lot's O' Nuts ($55.84\%$)** and **Wicked Choccy's ($40.73\%$)**. The remaining three factories operate at less than $4\%$ combined capacity, leaving the Midwest and Northeast vulnerable to extended cross-country transit lines.

---

## 🖥️ Streamlit Dashboard Tour (6 Pages)

### Page 1: Executive Overview
- **Strategic KPI Cards:** Real-time visibility into Total Volume ($10,194$), Operational Lead Time ($4.29\text{ d}$), Delayed Orders, Delay Rate, and Revenue.
- **Automated SLA Banner:** Interactive alert highlighting high-value orders ($> \$50$) breaching SLA targets with a direct 1-click **"🚨 Review At-Risk Orders"** navigation button to Page 5.
- **Top 10 Fastest & Slowest Corridors:** Horizontal bar charts utilizing concise state codes with rich hover metadata.
- **Monthly Volume & Delay Trends:** Dual-axis temporal analysis tracking seasonal shipping spikes.
- **Dedicated Factory Composite Efficiency Rating:** Isolated rating tile adjacent to factory benchmarks.

### Page 2: Shipping Mode Comparison
- **Carrier Class Benchmarks:** Standard Class ($5.01\text{ d}$), Second Class ($3.23\text{ d}$), First Class ($2.18\text{ d}$), Same Day ($0.05\text{ d}$).
- **Speed vs. Delay Trade-Off Matrix:** Clear identification of carrier reliability gaps.
- **SLA Violation Distribution:** Boxplots illustrating lead-time variance and long-tail carrier breaches.

### Page 3: Geographical Route Analysis
- **PyDeck 3D Great-Circle Arcs:** Physical flight paths and transit corridors originating from all 5 manufacturing facilities to North American destination centroids.
- **State Choropleth Heatmap:** Visual identification of geographic bottlenecks in Washington, California, New York, and Canadian provinces.

### Page 4: Factory Performance
- **Workload Imbalance Scorecard:** Highlights the $96.57\%$ network concentration in Arizona and Georgia.
- **Turnaround Consistency Matrix:** Lead time IQR and standard deviation comparisons by production hub.
- **SKU Allocation Breakdown:** Stacked volume distributions across manufacturing lines.

### Page 5: Order-Level Drill-Down & SLA Exception Triage
- **Multi-Parameter Search:** Real-time search across Order IDs, Customer IDs, SKU names, and destination states.
- **Dedicated Priority Triage Queue:** Filtered view of at-risk high-value customers with recommended operational intervention playbooks.
- **1-Click Formatted CSV Export:** Instant operational exception data extraction for dispatch and customer service teams.

### Page 6: Research Support & Whitepaper
- **Mathematical Formulations:** KaTeX-rendered equations for Great-Circle Haversine distance and SLA performance index.
- **Policy Recommendations & Limitations:** Detailed discussion on processing vs delivery time distinctions and data governance findings.

---

## 💡 Key Supply Chain Insights & Recommendations

1. **Decentralize Chocolate Manufacturing:**
   - *Problem:* Lot's O' Nuts (AZ) and Wicked Choccy's (GA) absorb $96.57\%$ of orders, forcing cross-country hauls exceeding $2,200\text{ miles}$ to the Pacific Northwest and New England.
   - *Action:* Reallocate $15-20\%$ of high-turnover chocolate SKUs to Memphis (*The Other Factory*) and Rock Island (*Secret Factory*), trimming average route distance by $240\text{ miles}$ and lead time by $0.8\text{ days}$.
2. **Standard Class Ground SLA Renegotiation:**
   - *Problem:* Standard Class averages $5.01\text{ days}$ fulfillment, driving $84.2\%$ of total customer complaints.
   - *Action:* Enforce strict contractual carrier penalties for ground shipments exceeding 6 business days.
3. **Automated High-Value Customer Protection Protocol:**
   - *Problem:* High-value orders exceeding $\$50$ currently breach SLA targets, risking immediate account churn.
   - *Action:* Implement automated dispatch flags: any order $> \$50$ remaining unfulfilled at 48 hours must automatically be upgraded to First Class or Second Class at carrier expense.

---

## 💻 Installation & Quickstart

### Option A: Running the Streamlit Web Dashboard Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/mansipujara01/Nassau-Candy-Shipping-Analysis.git
   cd Nassau-Candy-Shipping-Analysis
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r Nassau_Candy/requirements.txt
   ```

4. **Launch the application:**
   ```bash
   streamlit run Nassau_Candy/app.py
   ```
   Open your browser at `http://localhost:8501`.

---

### Option B: Deploy Live on Streamlit Community Cloud (Free 24/7 Hosting)

1. Upload this repository to your GitHub account.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **Create app**, select your `Nassau-Candy-Shipping-Analysis` repository, set branch to `main`, and set Main file path to `Nassau_Candy/app.py`.
4. Click **Deploy!** — your dashboard will be live 24/7 on a public `*.streamlit.app` URL.

---

## 📂 Project Structure

```
Nassau-Candy-Shipping-Analysis/
├── .gitignore                                         # Git ignore rules
├── .streamlit/
│   └── config.toml                                    # Dark-navy Streamlit theme configuration
├── README.md                                          # Comprehensive project documentation
├── LICENSE                                            # MIT License
└── Nassau_Candy/
    ├── app.py                                         # Streamlit Web Dashboard entrypoint
    ├── requirements.txt                               # Python dependencies (Streamlit Cloud & local)
    ├── notebooks/
    │   └── Nassau_Candy_Shipping_Analytics_EDA.ipynb  # End-to-end Jupyter EDA & ML modeling
    ├── docs/
    │   └── Nassau_Candy_Logistics_Executive_Report.md # Formal stakeholder & executive report
    ├── data/
    │   └── Nassau Candy Distributor.csv               # Raw order & shipment dataset
    └── src/
        ├── config.py                                  # Colors, coordinates & factory mappings
        ├── data_engine.py                             # Cleaning, haversine & leaderboard engine
        ├── ui_components.py                           # Custom dark CSS, header & synchronized filters
        └── views/
            ├── executive_overview.py                  # Page 1: Executive KPIs & alerts
            ├── shipping_modes.py                      # Page 2: Carrier benchmarking
            ├── geographical_analysis.py               # Page 3: PyDeck 3D map & choropleth
            ├── factory_performance.py                 # Page 4: Workload & factory scorecards
            ├── order_drilldown.py                     # Page 5: Search & high-value triage queue
            └── research_summary.py                    # Page 6: KaTeX formulations & whitepaper
```

---

## 👤 Author & Contribution

**Supply Chain Data Analytics & BI Project**  
*Nassau Candy Logistics Intelligence Portfolio*  
- **Documentation:** Available in [`Nassau_Candy/docs/Nassau_Candy_Logistics_Executive_Report.md`](Nassau_Candy/docs/Nassau_Candy_Logistics_Executive_Report.md)  
- **Analysis Notebook:** Available in [`Nassau_Candy/notebooks/Nassau_Candy_Shipping_Analytics_EDA.ipynb`](Nassau_Candy/notebooks/Nassau_Candy_Shipping_Analytics_EDA.ipynb)  

---

## 📜 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
