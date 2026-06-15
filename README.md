# ESG & E-Waste Strategic Dashboard 🌍♻️

### Executive Intelligence | Medallion Architecture

[🇺🇸 English](README.md) • [🇧🇷 Português](README.pt-BR.md)

---

> ⚠️ **Important Notice**
>
> This project was developed exclusively for educational and portfolio purposes. All datasets, metrics, logistical assumptions, and generated reports are fictional and should not be interpreted as production-grade corporate reporting.

---

<p align="center">
  <img src="docs/images/banner.png" alt="ESG & E-Waste Dashboard Banner" width="100%">
</p>

---

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![DuckDB](https://img.shields.io/badge/DuckDB-Analytics-yellow)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Engineering-lightgrey)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-purple)
![Pydeck](https://img.shields.io/badge/Pydeck-Geospatial-green)
![ESG](https://img.shields.io/badge/ESG-Analytics-success)

---

# 📖 About the Project

This project was designed to connect two increasingly important domains in modern organizations:

* Data Engineering
* ESG (Environmental, Social and Governance)

The chosen business scenario focuses on Electronic Waste (E-Waste) reverse logistics. As the volume of discarded electronic equipment continues to grow worldwide, organizations face increasing challenges related to transportation costs, recycling compliance, environmental impact, and operational governance.

The solution simulates a complete analytical workflow, from raw data generation and validation to executive dashboards and automated reporting, allowing users to explore ESG performance indicators and logistics efficiency through an interactive experience.

---

# 🏗️ Architecture

The project follows a simplified **Medallion Architecture**, prioritizing modularity, maintainability, and separation of concerns.

```mermaid
flowchart LR

%% ============================================================
%% DATA GENERATION
%% ============================================================

subgraph DG["📦 Data Generation"]
    A["⚙️ generate_data.py<br/>Synthetic E-Waste Dataset"]
end

%% ============================================================
%% RAW LAYER
%% ============================================================

subgraph RAW["🥉 Raw Layer"]
    B["📄 Raw Parquet Files"]
end

%% ============================================================
%% DATA ENGINE
%% ============================================================

subgraph DE["⚡ Data Engine"]
    C["🔍 Data Validation"]
    D["🛡️ Quality Rules"]
    E["📊 Business Transformations"]
end

%% ============================================================
%% GOLD LAYER
%% ============================================================

subgraph GOLD["🥇 Gold Layer"]
    F["💾 fact_waste_logistics.parquet"]
end

%% ============================================================
%% ANALYTICS
%% ============================================================

subgraph ANALYTICS["🦆 DuckDB Analytics Engine"]
    G["🧠 DuckDB<br/>OLAP Queries"]
end

%% ============================================================
%% PRESENTATION
%% ============================================================

subgraph PRESENTATION["📈 Presentation Layer"]
    H["🌐 Streamlit Dashboard"]
    I["📄 Executive PDF"]
    J["📑 Analytical PDF"]
    K["📥 CSV Exports"]
end

%% ============================================================
%% FEATURES
%% ============================================================

subgraph FEATURES["🎯 ESG Intelligence"]
    L["♻️ Recycling KPIs"]
    M["🌍 Carbon Footprint"]
    N["🚚 Logistics Performance"]
    O["🚨 Audit & Anomaly Detection"]
end

%% ============================================================
%% FLOW
%% ============================================================

A --> B

B --> C
C --> D
D --> E
E --> F

F --> G

G --> H
G --> I
G --> J
G --> K

H --> L
H --> M
H --> N
H --> O

%% ============================================================
%% COLORS
%% ============================================================

style DG fill:#D6EAF8,stroke:#21618C,stroke-width:2px
style RAW fill:#FADBD8,stroke:#943126,stroke-width:2px
style DE fill:#FCF3CF,stroke:#B7950B,stroke-width:2px
style GOLD fill:#D5F5E3,stroke:#1E8449,stroke-width:2px
style ANALYTICS fill:#EBDEF0,stroke:#6C3483,stroke-width:2px
style PRESENTATION fill:#D4E6F1,stroke:#2471A3,stroke-width:2px
style FEATURES fill:#E8F8F5,stroke:#117A65,stroke-width:2px
```

### Infrastructure Layer (`config.py`)

Centralizes project configuration and file paths, eliminating hardcoded values and ensuring portability across environments.

### Data Generation Layer (`generate_data.py`)

Creates synthetic datasets according to user-selected parameters and exports them as Parquet files.

### Data Layer (`data_engine.py`)

Acts as the analytical engine of the application.

Responsibilities include:

* Raw data validation
* Data quality enforcement
* Gold layer generation
* DuckDB integration
* SQL Injection protection through Prepared Statements

### Internationalization Layer (`i18n.py`)

Acts as the Single Source of Truth for:

* UI labels
* Languages
* Color palettes
* Visual configuration

The entire application dynamically switches between Portuguese and English through this module.

### Reporting Layer (`report_engine.py`)

Handles PDF and CSV generation independently from the dashboard logic, maintaining clear separation between analytical processing and presentation.

---

# 📸 Dashboard Preview


## Overview Page

<p align="center">
  <img src="docs/images/overview.png" alt="Overview Dashboard" width="90%">
</p>

## Internal Benchmarking Page

<p align="center">
  <img src="docs/images/benchmarking.png" alt="Benchmarking Dashboard" width="90%">
</p>

## Executive Report

<p align="center">
  <img src="docs/images/executive_report.png" alt="Executive Report" width="90%">
</p>

## Full Analytical Report

<p align="center">
  <img src="docs/images/analytical_report.png" alt="Full Analytical Report" width="90%">
</p>

---

# 🚀 Features

## Overview Dashboard

### Executive KPIs

* Total Collected Mass (T)
* Total Logistics Spend
* Carbon Footprint (CO₂)
* Recycling Rate

### ESG Compliance Audit

Dynamic compliance indicator that evaluates whether the selected branch meets the defined recycling target.

### Volumetric Throughput Analysis

Time-series visualization that tracks disposal volume behavior over time.

### Material Composition Analysis

Donut chart detailing the proportional distribution of material categories.

### Financial Scale Correlation

Scatter plot evaluating freight efficiency relative to transported mass.

### Consolidated Metrics Table

Summary table containing:

* Total Collected Mass
* Total Logistics Spend
* Recycling Rate
* Relative Cost (BRL / T.KM)

---

## Internal Benchmarking

### Performance Rankings

Horizontal bar charts comparing:

* Total processed mass
* Relative transportation cost
* Recycling performance

### 3D Logistics Route Mapping (Pydeck)

Interactive WebGL visualization displaying transportation routes from operational branches to the central consolidation hub.

### Statistical Anomaly Detection (+2 Sigma)

Automated auditing mechanism that identifies transactions with unusually high transportation costs using standard deviation analysis.

### Audit Rankings

Branch comparison against the selected recycling target.

---

## Filters & Parameters

Users can dynamically filter data by:

* Language
* Recycling Target
* Material Category
* Time Period
* Operational Branch

---

# 📄 Reporting & Exports

## Executive PDF Report

Includes:

* Total Collected Mass
* Total Logistics Spend
* Network Compliance Rate
* Branch Performance Analysis
* Audit Alerts

---

## Full Analytical PDF Report

Includes:

* Executive KPIs
* Operational Performance
* Material Composition
* Throughput by Node
* Financial Correlation
* Audit Rankings
* Audit Alerts

---

## CSV Exports

### Benchmarking Dataset

Branch comparison including:

* Total Collected Mass
* Logistics Spend
* Recycling Rate
* Relative Cost (BRL / T.KM)

### Raw Transportation Dataset

Complete transportation records including anomaly flags.

---

# 🛠️ Technology Stack

| Technology     | Purpose                    |
| -------------- | -------------------------- |
| Python         | Core Programming Language  |
| Streamlit      | Dashboard Interface        |
| DuckDB         | Analytical Engine          |
| Pandas         | Data Processing            |
| Plotly Express | Interactive Visualizations |
| Pydeck         | Geospatial Analytics       |
| WeasyPrint     | PDF Generation             |
| HTML/CSS       | Report Templates           |
| Matplotlib     | Static Report Charts       |
| Seaborn        | Statistical Visualizations |

---

# ⚙️ Installation & Setup

## Prerequisites

* Python 3.10+

---

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/logistics-and-ewaste-project.git

cd logistics-and-ewaste-project
```

### 2. Create a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate Sample Data

```bash
python scripts/generate_data.py
```

> The data engine automatically validates the generated dataset and creates the Gold analytical layer (`fact_waste_logistics.parquet`) during the first execution.

### 5. Launch the Application

```bash
streamlit run src/app.py
```

---

# 🎯 Learning Objectives

This project was developed to demonstrate practical experience with:

* Data Engineering
* Medallion Architecture
* DuckDB
* Analytical Dashboards
* ESG Analytics
* Data Modeling
* Automated Reporting
* Streamlit Development
* Data Storytelling

---

# 🔮 Future Improvements

Potential future enhancements include:

* Real-time data ingestion
* Cloud deployment
* Authentication and access control
* ESG benchmark simulation scenarios
* Automated data quality monitoring
* Interactive what-if analysis

---

# 🙏 Acknowledgements

This project was created as part of a personal learning and portfolio-building journey focused on Data Engineering, Analytics Engineering, and ESG-oriented business intelligence solutions.
