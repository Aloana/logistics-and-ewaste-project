import os
import sys
import pytest
import pandas as pd
import duckdb
import streamlit as st

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), "scripts"))

from generate_data import haversine_distance
import data_engine as engine


@pytest.fixture(autouse=True)
def setup_isolated_test_database():
    """
    Data Pipeline Fixture: Forces a pristine, isolated in-memory DuckDB connection
    for each distinct test run, completely avoiding framework session cross-contamination.
    """
    st.session_state.duckdb_con = duckdb.connect(database=":memory:")
    yield

    st.session_state.duckdb_con.close()
    if "duckdb_con" in st.session_state:
        del st.session_state.duckdb_con


# =====================================================================
# 1. UNIT TESTS: GEOLOCATION AND SQL PARAMETERIZATION
# =====================================================================


def test_haversine_distance_accuracy():
    """Validates the accuracy of the Haversine formula against known geodesic benchmarks."""
    calculated_dist = haversine_distance(-23.5505, -46.6333, -22.9068, -43.1729)
    assert isinstance(calculated_dist, float)
    assert 350.0 <= calculated_dist <= 365.0


def test_haversine_same_point_is_zero():
    """Ensures that the distance between identical coordinates evaluates strictly to zero."""
    dist = haversine_distance(-15.7938, -47.8828, -15.7938, -47.8828)
    assert dist == 0.0


def test_where_clause_generation_gold_schema():
    """Validates dynamic SQL WHERE string assembly and Prepared Statement parameters extraction."""
    clause, params = engine.build_where_clause(
        "Todas", ["Small Equipment"], ["01", "02"]
    )

    assert "branch_name" not in clause
    assert "material_category IN (?)" in clause
    assert "record_month IN (?, ?)" in clause

    assert params == ["Small Equipment", "01", "02"]


# =====================================================================
# 2. DATA RESILIENCE AND QUALITY ASSURANCE TESTS (DQA)
# =====================================================================


def test_data_quality_assertion_on_corrupted_data(tmp_path):
    """Ensures that records with corrupted metrics (negative values) block the pipeline compaction."""
    corrupted_data = [
        {
            "Disposal ID": "WEEE-ERR-01",
            "Date": "2025-01-01",
            "Branch": "São Paulo - SP",
            "Category": "Small Equipment",
            "Weight (Tons)": -2.5,
            "Disposal": "Recycling",
            "Distance (KM)": 100.0,
            "Cost/KM": 3.50,
            "Destination_HQ": "São Paulo - SP",
        }
    ]

    df = pd.DataFrame(corrupted_data)
    test_file_path = os.path.join(tmp_path, "corrupted_test.parquet")
    df.to_parquet(test_file_path, index=False)

    with pytest.raises(ValueError, match="Data Quality Breach"):
        engine.process_to_gold_layer(test_file_path)


def test_handling_division_by_zero_on_empty_metrics(tmp_path):
    """Ensures mathematical resilience (NULLIF) preventing division by zero errors on KPI calculations."""
    empty_data = [
        {
            "Disposal ID": "WEEE-ZERO-01",
            "Date": "2025-01-01",
            "Branch": "São Paulo - SP",
            "Category": "Small Equipment",
            "Weight (Tons)": 0.0,
            "Disposal": "Sanitary Landfill",
            "Distance (KM)": 0.0,
            "Cost/KM": 0.0,
            "Destination_HQ": "São Paulo - SP",
        }
    ]

    df = pd.DataFrame(empty_data)
    raw_path = os.path.join(tmp_path, "empty_raw.parquet")
    df.to_parquet(raw_path, index=False)

    gold_path = engine.process_to_gold_layer(raw_path)
    kpis = engine.load_kpis.__wrapped__(gold_path, selected_branch="Todas")

    assert kpis["total_mass"] == 0.0
    assert kpis["v_rate"] == 0.0
    assert kpis["t_km_efficiency"] == 0.0


# =====================================================================
# 3. BUSINESS RULES AND ADVANCED ALGORITHMS TESTS
# =====================================================================


def test_carbon_footprint_calculation_accuracy(tmp_path):
    """Validates the business logic for Corporate CO2 emission calculations."""
    mock_data = [
        {
            "Disposal ID": "WEEE-CO2-01",
            "Date": "2025-01-01",
            "Branch": "São Paulo - SP",
            "Category": "Small Equipment",
            "Weight (Tons)": 10.0,
            "Disposal": "Recycling",
            "Distance (KM)": 100.0,
            "Cost/KM": 2.00,
            "Destination_HQ": "São Paulo - SP",
        }
    ]

    df = pd.DataFrame(mock_data)
    raw_path = os.path.join(tmp_path, "co2_raw.parquet")
    df.to_parquet(raw_path, index=False)

    gold_path = engine.process_to_gold_layer(raw_path)
    kpis = engine.load_kpis.__wrapped__(gold_path)

    assert kpis["carbon_footprint"] == 120.0


def test_pipeline_gold_layer_idempotency(tmp_path):
    """Ensures that the Gold layer processing is idempotent and prevents data duplication."""
    mock_record = [
        {
            "Disposal ID": "WEEE-IDEM-01",
            "Date": "2025-01-15",
            "Branch": "Curitiba - PR",
            "Category": "Screens/Monitors",
            "Weight (Tons)": 10.5,
            "Disposal": "Recycling",
            "Distance (KM)": 400.0,
            "Cost/KM": 2.80,
            "Destination_HQ": "São Paulo - SP",
        }
    ]

    df = pd.DataFrame(mock_record)
    raw_path = os.path.join(tmp_path, "idempotency_raw.parquet")
    df.to_parquet(raw_path, index=False)

    gold_path_1 = engine.process_to_gold_layer(raw_path)
    gold_path_2 = engine.process_to_gold_layer(raw_path)

    con = duckdb.connect(database=":memory:")
    total_rows = con.execute(
        f"SELECT COUNT(*) FROM read_parquet('{gold_path_2}')"
    ).fetchone()[0]
    con.close()

    assert total_rows == 1


def test_logistical_outlier_detection_algorithm(tmp_path):
    """Validates if the statistical audit engine (+2 Sigma) correctly isolates freight anomalies."""
    base_logistics = [
        {
            "Disposal ID": "WEEE-N1",
            "Date": "2025-05-01",
            "Branch": "Rio de Janeiro - RJ",
            "Category": "Small Equipment",
            "Weight (Tons)": 20.0,
            "Disposal": "Recycling",
            "Distance (KM)": 300.0,
            "Cost/KM": 2.00,
            "Destination_HQ": "São Paulo - SP",
        },
        {
            "Disposal ID": "WEEE-N2",
            "Date": "2025-05-02",
            "Branch": "Rio de Janeiro - RJ",
            "Category": "Small Equipment",
            "Weight (Tons)": 20.0,
            "Disposal": "Recycling",
            "Distance (KM)": 300.0,
            "Cost/KM": 2.00,
            "Destination_HQ": "São Paulo - SP",
        },
        {
            "Disposal ID": "WEEE-N3",
            "Date": "2025-05-03",
            "Branch": "Rio de Janeiro - RJ",
            "Category": "Small Equipment",
            "Weight (Tons)": 20.0,
            "Disposal": "Recycling",
            "Distance (KM)": 300.0,
            "Cost/KM": 2.00,
            "Destination_HQ": "São Paulo - SP",
        },
        {
            "Disposal ID": "WEEE-N4",
            "Date": "2025-05-04",
            "Branch": "Rio de Janeiro - RJ",
            "Category": "Small Equipment",
            "Weight (Tons)": 20.0,
            "Disposal": "Recycling",
            "Distance (KM)": 300.0,
            "Cost/KM": 2.00,
            "Destination_HQ": "São Paulo - SP",
        },
        {
            "Disposal ID": "WEEE-N5",
            "Date": "2025-05-05",
            "Branch": "Rio de Janeiro - RJ",
            "Category": "Small Equipment",
            "Weight (Tons)": 20.0,
            "Disposal": "Recycling",
            "Distance (KM)": 300.0,
            "Cost/KM": 2.00,
            "Destination_HQ": "São Paulo - SP",
        },
        {
            "Disposal ID": "WEEE-OUTLIER",
            "Date": "2025-05-06",
            "Branch": "Belo Horizonte - MG",
            "Category": "Small Equipment",
            "Weight (Tons)": 0.1,
            "Disposal": "Recycling",
            "Distance (KM)": 1.0,
            "Cost/KM": 500.00,
            "Destination_HQ": "São Paulo - SP",
        },
    ]

    df = pd.DataFrame(base_logistics)
    test_raw_path = os.path.join(tmp_path, "outlier_raw.parquet")
    df.to_parquet(test_raw_path, index=False)

    test_gold_path = engine.process_to_gold_layer(test_raw_path)
    df_anomalies = engine.detect_logistical_outliers.__wrapped__(test_gold_path)

    assert len(df_anomalies) == 1
    assert df_anomalies.iloc[0]["id"] == "WEEE-OUTLIER"
