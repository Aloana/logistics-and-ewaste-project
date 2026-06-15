import os
import glob
import duckdb
import streamlit as st
from config import DATA_RAW_DIR, DATA_GOLD_DIR

CARBON_EMISSION_FACTOR = 0.12


def get_duckdb_connection():
    if "duckdb_con" not in st.session_state:
        st.session_state.duckdb_con = duckdb.connect(database=":memory:")
    return st.session_state.duckdb_con


def get_latest_data_path():
    list_of_files = glob.glob(os.path.join(DATA_RAW_DIR, "*.parquet"))
    if not list_of_files:
        raise FileNotFoundError(f"No Parquet files found in {DATA_RAW_DIR} directory.")
    raw_path = max(list_of_files, key=os.path.getctime)

    gold_path = process_to_gold_layer(raw_path)
    return gold_path


def process_to_gold_layer(raw_path):
    gold_dir = DATA_GOLD_DIR
    os.makedirs(gold_dir, exist_ok=True)
    gold_path = os.path.join(gold_dir, "fact_waste_logistics.parquet")

    con = get_duckdb_connection()

    anomalies = con.execute(f"""
        SELECT COUNT(*) FROM read_parquet('{raw_path}')
        WHERE "Weight (Tons)" < 0 OR "Distance (KM)" < 0 OR "Cost/KM" < 0
    """).fetchone()[0]

    if anomalies > 0:
        raise ValueError(
            f"Data Quality Breach: {anomalies} corrupted records found in Raw layer."
        )

    con.execute(f"""
        COPY (
            SELECT 
                "Disposal ID" as disposal_id,
                CAST("Date" AS DATE) as record_date,
                STRFTIME(CAST("Date" AS DATE), '%m') as record_month,
                "Branch" as branch_name,
                "Category" as material_category,
                "Disposal" as disposal_type,
                ROUND("Weight (Tons)", 4) as weight_tons,
                ROUND("Distance (KM)", 2) as distance_km,
                ROUND("Cost/KM", 2) as cost_per_km,
                ROUND("Distance (KM)" * "Cost/KM", 2) as total_freight_cost,
                "Destination_HQ" as destination_hq
            FROM read_parquet('{raw_path}')
        ) TO '{gold_path}' (FORMAT 'PARQUET', COMPRESSION 'SNAPPY')
    """)
    return gold_path


def build_where_clause(
    selected_branch=None, selected_categories=None, selected_months=None
):
    clauses = []
    params = []

    if selected_branch and selected_branch not in ["All", "Todas"]:
        clauses.append("branch_name = ?")
        params.append(selected_branch)

    if selected_categories:
        placeholders = ", ".join(["?"] * len(selected_categories))
        clauses.append(f"material_category IN ({placeholders})")
        params.extend(selected_categories)

    if selected_months:
        placeholders = ", ".join(["?"] * len(selected_months))
        clauses.append(f"record_month IN ({placeholders})")
        params.extend(selected_months)

    where_string = "WHERE " + " AND ".join(clauses) if clauses else ""
    return where_string, params


@st.cache_data
def get_unique_dimensions(file_path):
    con = get_duckdb_connection()
    query = f"""
        SELECT ARR_GEN.branches, ARR_GEN.categories, ARR_GEN.months
        FROM (
            SELECT 
                LIST(DISTINCT branch_name ORDER BY branch_name) as branches,
                LIST(DISTINCT material_category ORDER BY material_category) as categories,
                LIST(DISTINCT record_month ORDER BY 1) as months
            FROM read_parquet('{file_path}')
        ) AS ARR_GEN
    """
    res = con.execute(query).fetchone()
    return (res[0] or [], res[1] or [], res[2] or [])


@st.cache_data
def load_kpis(
    file_path, selected_branch=None, selected_categories=None, selected_months=None
):
    con = get_duckdb_connection()
    where_clause, params = build_where_clause(
        selected_branch, selected_categories, selected_months
    )

    query = f"""
        SELECT 
            COALESCE(SUM(weight_tons), 0.0) as total_mass,
            COALESCE(SUM(total_freight_cost), 0.0) as total_spend,
            COALESCE(SUM(distance_km * weight_tons * {CARBON_EMISSION_FACTOR}), 0.0) as carbon_footprint,
            ROUND(
                (COALESCE(SUM(CASE WHEN disposal_type IN ('Recycling', 'Co-processing') THEN weight_tons ELSE 0 END), 0.0) / 
                NULLIF(SUM(weight_tons), 0)) * 100, 2
            ) as v_rate,
            ROUND(
                COALESCE(SUM(total_freight_cost) / NULLIF(SUM(distance_km * weight_tons), 0), 0.0), 4
            ) as t_km_efficiency
        FROM read_parquet('{file_path}')
        {where_clause}
    """

    res = con.execute(query, params).fetchone()

    return {
        "total_mass": round(res[0] or 0.0, 2),
        "total_spend": round(res[1] or 0.0, 2),
        "carbon_footprint": round(res[2] or 0.0, 2),
        "v_rate": res[3] or 0.0,
        "t_km_efficiency": round(res[4] or 0.0, 2),
    }


@st.cache_data
def get_throughput_data(
    file_path, selected_branch=None, selected_categories=None, selected_months=None
):
    con = get_duckdb_connection()
    where_clause, params = build_where_clause(
        selected_branch, selected_categories, selected_months
    )

    query = f"""
        SELECT record_month as Month, SUM(weight_tons) as Total_Weight
        FROM read_parquet('{file_path}') 
        {where_clause}
        GROUP BY Month ORDER BY Month
    """
    return con.execute(query, params).df()


@st.cache_data
def get_material_mix(
    file_path, selected_branch=None, selected_categories=None, selected_months=None
):
    con = get_duckdb_connection()
    where_clause, params = build_where_clause(
        selected_branch, selected_categories, selected_months
    )

    query = f"""
        SELECT material_category as Category, SUM(weight_tons) as Total_Weight
        FROM read_parquet('{file_path}') 
        {where_clause}
        GROUP BY Category
    """

    return con.execute(query, params).df()


@st.cache_data
def get_financial_correlation(
    file_path, selected_branch=None, selected_categories=None, selected_months=None
):
    con = get_duckdb_connection()
    where_clause, params = build_where_clause(
        selected_branch, selected_categories, selected_months
    )

    query = f"""
        SELECT weight_tons as "Weight (Tons)", total_freight_cost as Freight_Cost, material_category as Category
        FROM read_parquet('{file_path}') 
        {where_clause}
    """
    return con.execute(query, params).df()


@st.cache_data
def get_branch_comparison_data(
    file_path, selected_categories=None, selected_months=None
):
    con = get_duckdb_connection()
    where_clause, params = build_where_clause(
        None, selected_categories, selected_months
    )

    query = f"""
        SELECT 
            branch_name as "Branch",
            ROUND(SUM(weight_tons), 2) as "Total_Mass",
            ROUND(SUM(total_freight_cost), 2) as "Total_Spend",
            ROUND(
                (SUM(CASE WHEN disposal_type IN ('Recycling', 'Co-processing') THEN weight_tons ELSE 0 END) / 
                NULLIF(SUM(weight_tons), 0)) * 100, 2
            ) as "Branch_V_Rate",
            ROUND(
                SUM(total_freight_cost) / NULLIF(SUM(distance_km * weight_tons), 0), 4
            ) as "Relative_Cost_T_KM"
        FROM read_parquet('{file_path}')
        {where_clause}
        GROUP BY branch_name ORDER BY Total_Mass DESC
    """
    return con.execute(query, params).df()


@st.cache_data
def get_geo_routing_data(file_path, selected_categories=None, selected_months=None):
    con = get_duckdb_connection()
    where_clause, params = build_where_clause(
        None, selected_categories, selected_months
    )

    hq_query = (
        f"SELECT DISTINCT destination_hq FROM read_parquet('{file_path}') LIMIT 1"
    )
    hq_name_res = con.execute(hq_query).fetchone()
    hq_name = hq_name_res[0] if hq_name_res else "São Paulo - SP"

    query = f"""
        SELECT 
            branch_name as origin_name,
            SUM(weight_tons) as total_mass,
            SUM(distance_km * weight_tons * {CARBON_EMISSION_FACTOR}) as total_co2
        FROM read_parquet('{file_path}')
        {where_clause}
        GROUP BY branch_name
    """
    return con.execute(query, params).df(), hq_name


@st.cache_data
def detect_logistical_outliers(
    file_path, selected_categories=None, selected_months=None
):
    con = get_duckdb_connection()
    where_clause, params = build_where_clause(
        None, selected_categories, selected_months
    )

    query = f"""
        WITH calculation_metrics AS (
            SELECT 
                disposal_id,
                branch_name,
                material_category,
                weight_tons,
                distance_km,
                total_freight_cost,
                (total_freight_cost / NULLIF(distance_km * weight_tons, 0)) as unit_cost_t_km
            FROM read_parquet('{file_path}')
            {where_clause}
        ),
        statistical_bounds AS (
            SELECT 
                AVG(unit_cost_t_km) as global_mean,
                STDDEV_SAMP(unit_cost_t_km) as global_stddev
            FROM calculation_metrics
        )
        SELECT 
            c.disposal_id as "id",
            c.branch_name as "branch",
            c.material_category as "category",
            ROUND(c.weight_tons, 2) as "weight",
            ROUND(c.total_freight_cost, 2) as "freight_cost",
            ROUND(c.unit_cost_t_km, 4) as "unit_cost"
        FROM calculation_metrics c, statistical_bounds s
        WHERE c.unit_cost_t_km > (s.global_mean + (2 * s.global_stddev))
        ORDER BY c.unit_cost_t_km DESC
    """
    return con.execute(query, params).df()


@st.cache_data
def get_full_transaction_data(
    file_path, selected_categories=None, selected_months=None
):
    con = get_duckdb_connection()
    where_clause, params = build_where_clause(
        None, selected_categories, selected_months
    )

    query = f"""
        WITH base AS (
            SELECT 
                disposal_id, record_date, branch_name, material_category, 
                disposal_type, weight_tons, distance_km, cost_per_km, 
                total_freight_cost, destination_hq,
                (total_freight_cost / NULLIF(distance_km * weight_tons, 0)) as unit_cost_t_km
            FROM read_parquet('{file_path}')
            {where_clause}
        ),
        stats AS (
            SELECT AVG(unit_cost_t_km) as avg_cost, STDDEV_SAMP(unit_cost_t_km) as std_cost 
            FROM base
        )
        SELECT 
            b.disposal_id, b.record_date, b.branch_name, b.material_category, b.disposal_type,
            ROUND(b.weight_tons, 4) as weight_tons, 
            ROUND(b.distance_km, 2) as distance_km, 
            ROUND(b.cost_per_km, 2) as cost_per_km, 
            ROUND(b.total_freight_cost, 2) as total_freight_cost, 
            b.destination_hq, ROUND(b.unit_cost_t_km, 4) as unit_cost_t_km,
            CASE WHEN b.unit_cost_t_km > (s.avg_cost + (2 * s.std_cost)) THEN 'SIM' ELSE 'NAO' END as is_audit_outlier
        FROM base b, stats s
        ORDER BY b.record_date DESC
    """
    return con.execute(query, params).df()
