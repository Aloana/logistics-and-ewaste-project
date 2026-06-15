import streamlit as st
import plotly.express as px
import pandas as pd
import pydeck as pdk
import json
from i18n import I18N, THEME_COLORS, get_category_key, format_number, CHART_PALETTE
import data_engine as engine
import report_engine as reporter

# ==========================================
# UI COMPONENT TEMPLATES (DRY PRINCIPLE)
# ==========================================
HTML_SECTION_TITLE = (
    "<div style='font-size: 16px; font-weight: 700; "
    f"color: {THEME_COLORS['text']}; "
    "margin-top: {mt}px; margin-bottom: {mb}px;'>{title}</div>"
)

HTML_METRIC_CARD = f"""
<div style="background-color:{{bg_card}}; border-left: 8px solid {{border_color}}; padding: 15px; border-radius: 5px; margin-top: {{mt}}px; margin-bottom: {{mb}}px;">
    <span style="color:{THEME_COLORS['text']}; font-weight:bold; font-size:14px; letter-spacing: 1px;">{{label}}</span><br>
    <span style="color:{{val_color}}; font-size:{{val_size}}px; font-weight:{{val_weight}};">{{value}}</span>
</div>
"""

HTML_INFO_BOX = f"""
<div style="background-color:{{bg_card}}; border-left: 8px solid {THEME_COLORS['text_muted']}; padding: 15px; border-radius: 5px;">
    <span style="color:{THEME_COLORS['text_info']}; font-size:16px; font-weight:700;">{{msg}}</span>
</div>
"""

HTML_ALERT_BOX = """
<div style="background-color: {bg_color}; border-left: 4px solid {border_color}; padding: 10px 16px; border-radius: 4px; margin-bottom: 18px;">
    <span style="color: {text_color}; font-size: 14px; font-weight: {text_weight};">{msg}</span>
</div>
"""

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="ESG E-Waste Dashboard", layout="wide", initial_sidebar_state="expanded"
)


def apply_standard_layout(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")

    return fig


@st.cache_resource
def load_geo_registry():
    with open("data/geo_registry.json", "r", encoding="utf-8") as f:
        return json.load(f)


GEO_COORDINATES = load_geo_registry()


def render_logistics_map(df_geo, hq_city_name):
    if df_geo.empty:
        return

    hq_coords = GEO_COORDINATES.get(hq_city_name, {"lat": -23.5505, "lon": -46.6333})
    target_lat = hq_coords["lat"]
    target_lon = hq_coords["lon"]

    map_buffer = []
    for row in df_geo.itertuples():
        orig = row.origin_name

        if orig in GEO_COORDINATES and orig != hq_city_name:
            map_buffer.append(
                {
                    "from_name": orig,
                    "to_name": hq_city_name,
                    "start_lat": GEO_COORDINATES[orig]["lat"],
                    "start_lon": GEO_COORDINATES[orig]["lon"],
                    "end_lat": target_lat,
                    "end_lon": target_lon,
                    "mass_weight": float(row.total_mass),
                    "co2_emission": float(row.total_co2),
                }
            )

    if map_buffer:
        map_df = pd.DataFrame(map_buffer)
        max_mass = map_df["mass_weight"].max() or 1.0
        map_df["stroke_width"] = (map_df["mass_weight"] / max_mass) * 8 + 1

        view_state = pdk.ViewState(
            latitude=target_lat, longitude=target_lon, zoom=4, pitch=20
        )

        arc_layer = pdk.Layer(
            "ArcLayer",
            map_df,
            get_source_position="[start_lon, start_lat]",
            get_target_position="[end_lon, end_lat]",
            get_width="stroke_width",
            get_source_color=THEME_COLORS["map_source"],
            get_target_color=THEME_COLORS["map_target"],
            pickable=True,
            auto_highlight=True,
        )

        st.pydeck_chart(
            pdk.Deck(
                layers=[arc_layer],
                initial_view_state=view_state,
                map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
            )
        )


def main():
    try:
        data_path = engine.get_latest_data_path()
    except FileNotFoundError as e:
        st.error(str(e))
        return

    available_branches, available_categories, available_months = (
        engine.get_unique_dimensions(data_path)
    )

    # --- GLOBAL SIDEBAR FILTERS ---
    with st.sidebar:
        st.markdown("### Language / Idioma")
        lang_display = st.radio(
            label="Select Dashboard Language",
            options=["Português (PT)", "English (EN)"],
            label_visibility="collapsed",
        )
        current_lang = "pt" if "Português" in lang_display else "en"
        texts = I18N[current_lang]
        formats = texts["formats"]

        st.markdown("---")
        st.markdown(f"### {texts['ui_labels']['filter_title']}")

        st.markdown(f"**{texts['ui_labels']['esg_target_slider']}**")
        esg_target = st.slider(
            label="Target Definition Range",
            min_value=70,
            max_value=98,
            value=85,
            step=1,
            label_visibility="collapsed",
            key="esg_compliance_target_slider",
        )
        st.markdown("---")

        with st.expander(texts["ui_labels"]["cat_expander"]):
            translated_cats = {
                c: texts["categories"].get(c, c) for c in available_categories
            }
            select_all_cats = st.checkbox(texts["ui_labels"]["select_all"], value=True)

            if select_all_cats:
                selected_categories = available_categories
            else:
                selected_cat_labels = st.multiselect(
                    label=texts["ui_labels"]["selection_collapsed"],
                    options=list(translated_cats.values()),
                    default=list(translated_cats.values())[0:1],
                    label_visibility="collapsed",
                )
                selected_categories = [
                    get_category_key(lbl, current_lang) for lbl in selected_cat_labels
                ]

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown(f"**{texts['ui_labels']['time_period']}**")
        chronological_months = [
            "01",
            "02",
            "03",
            "04",
            "05",
            "06",
            "07",
            "08",
            "09",
            "10",
            "11",
            "12",
        ]
        available_months_set = set(available_months)
        filtered_chrono_months = [
            m for m in chronological_months if m in available_months_set
        ]
        slider_options = [texts["months"][m] for m in filtered_chrono_months]

        if (
            "time_slider_indices" not in st.session_state
            or st.session_state.time_slider_indices[0]
            > st.session_state.time_slider_indices[1]
        ):
            st.session_state.time_slider_indices = (0, len(slider_options) - 1)

        start_idx_curr, end_idx_curr = st.session_state.time_slider_indices
        if start_idx_curr >= len(slider_options) or end_idx_curr >= len(slider_options):
            start_idx_curr = 0
            end_idx_curr = len(slider_options) - 1

        selected_range = st.select_slider(
            label=texts["ui_labels"]["temporal_slider"],
            options=slider_options,
            value=(slider_options[start_idx_curr], slider_options[end_idx_curr]),
            label_visibility="collapsed",
            key=f"temporal_range_slider_{current_lang}",
        )

        start_month, end_month = selected_range
        start_idx = slider_options.index(start_month)
        end_idx = slider_options.index(end_month)
        st.session_state.time_slider_indices = (start_idx, end_idx)
        selected_months = filtered_chrono_months[start_idx : end_idx + 1]

    # --- TOP ROW HEADER WITH DATA EXPORT TRIGGER ---
    col_header, col_export = st.columns([4, 1])
    with col_header:
        st.title(texts["title"])
        st.subheader(texts["subtitle"])
        display_path = "/".join(data_path.replace("\\", "/").split("/")[-3:])

        st.markdown(f"`Database Origin (Medallion Gold): {display_path}`")

    all_option = texts["ui_labels"]["all"]
    global_kpis = engine.load_kpis(
        data_path, all_option, selected_categories, selected_months
    )
    df_outliers_live = engine.detect_logistical_outliers(
        data_path, selected_categories, selected_months
    )
    df_export_raw = engine.get_branch_comparison_data(
        data_path, selected_categories, selected_months
    )

    with col_export:
        st.markdown("<br><br>", unsafe_allow_html=True)

        report_opts = texts["ui_labels"]["report_names"]

        export_format_label = st.selectbox(
            label="Format / Tipo",
            options=list(report_opts.values()),
            label_visibility="collapsed",
            key="corporate_format_selector_dropdown",
        )

        report_map = {v: k for k, v in report_opts.items()}
        selected_key = report_map[export_format_label]

        df_geo_live, hq_city_name = engine.get_geo_routing_data(
            data_path, selected_categories, selected_months
        )
        meta_payload = {
            "months": selected_months,
            "categories": selected_categories,
            "hq_destination": hq_city_name,
            "data_path": data_path,
        }

        if selected_key == "csv_bench":
            file_data = reporter.generate_csv_report(df_export_raw, current_lang)
            file_name = f"esg_benchmarking_report_{current_lang}.csv"
            mime_type = "text/csv"

        elif selected_key == "csv_raw":
            df_raw_transactions = engine.get_full_transaction_data(
                data_path, selected_categories, selected_months
            )
            file_data = reporter.generate_full_transaction_report(
                df_raw_transactions, current_lang
            )
            file_name = f"esg_full_transactions_{current_lang}.csv"
            mime_type = "text/csv"

        elif selected_key == "basic":
            file_data = reporter.generate_pdf_report(
                df_compare=df_export_raw,
                df_outliers=df_outliers_live,
                kpis=global_kpis,
                metadata=meta_payload,
                current_lang=current_lang,
                quality="basic",
            )
            file_name = f"esg_executive_report_{current_lang}.pdf"
            mime_type = "application/pdf"

        else:
            df_global_throughput = engine.get_throughput_data(
                data_path, all_option, selected_categories, selected_months
            )
            df_global_mix = engine.get_material_mix(
                data_path, all_option, selected_categories, selected_months
            )
            df_global_corr = engine.get_financial_correlation(
                data_path, all_option, selected_categories, selected_months
            )

            file_data = reporter.generate_pdf_report(
                df_compare=df_export_raw,
                df_outliers=df_outliers_live,
                kpis=global_kpis,
                metadata=meta_payload,
                current_lang=current_lang,
                quality="gold",
                df_mix=df_global_mix,
                df_throughput=df_global_throughput,
                df_corr=df_global_corr,
            )
            file_name = f"esg_gold_standard_report_{current_lang}.pdf"
            mime_type = "application/pdf"

        st.download_button(
            label=texts["ui_labels"].get("btn_download", "Download Report"),
            data=file_data,
            file_name=file_name,
            mime=mime_type,
            use_container_width=True,
            key="corporate_central_exporter_trigger_btn",
        )

    st.markdown("---")

    if len(available_branches) > 1:
        tab_overview, tab_compare = st.tabs(
            [texts["tabs"]["overview"], texts["tabs"]["compare"]]
        )
    else:
        tab_overview = st.tabs([texts["tabs"]["overview"]])[0]
        tab_compare = None

    # ==========================================
    # PAGE 1: OVERVIEW
    # ==========================================
    with tab_overview:
        col_title, col_filter = st.columns([2, 1])
        with col_title:
            st.markdown(f"### {texts['tabs']['overview']}")
        with col_filter:
            all_option = texts["ui_labels"]["all"]
            selected_branch = st.selectbox(
                label=texts["cols"]["branch"],
                options=[all_option] + available_branches,
                key=f"overview_branch_selector_{current_lang}",
            )

        kpis_overview = engine.load_kpis(
            data_path, selected_branch, selected_categories, selected_months
        )
        total_mass = kpis_overview["total_mass"]

        if total_mass == 0:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(label=texts["kpis"]["mass"], value="0.0 T")
            with col2:
                st.metric(
                    label=texts["kpis"]["spend"],
                    value=format_number(0, current_lang, is_money=True),
                )
            with col3:
                st.metric(label=texts["kpis"]["carbon"], value="0.0 kg")
            with col4:
                st.metric(label=texts["kpis"]["recycling"], value="-")

            st.markdown(
                HTML_METRIC_CARD.format(
                    bg_card=THEME_COLORS["bg_card"],
                    border_color=THEME_COLORS["text_muted"],
                    mt=20,
                    mb=0,
                    label=texts["graphs"]["audit"],
                    val_color=THEME_COLORS["text_info"],
                    val_size=18,
                    val_weight=700,
                    value=texts["ui_labels"]["no_data_overview"],
                ),
                unsafe_allow_html=True,
            )

        else:
            v_rate = kpis_overview["v_rate"]
            audit_color = (
                THEME_COLORS["secondary"]
                if v_rate >= esg_target
                else THEME_COLORS["alert"]
            )
            audit_status = (
                texts["status"]["ok"]
                if v_rate >= esg_target
                else texts["status"]["fail"]
            )

            formatted_mass = f"{format_number(total_mass, current_lang)} T"
            formatted_spend = format_number(
                kpis_overview["total_spend"], current_lang, is_money=True
            )
            formatted_carbon = (
                f"{format_number(kpis_overview['carbon_footprint'], current_lang)} kg"
            )
            formatted_efficiency = format_number(
                kpis_overview["t_km_efficiency"],
                current_lang,
                is_money=True,
                decimals=4,
            )

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(label=texts["kpis"]["mass"], value=formatted_mass)
            with col2:
                st.metric(label=texts["kpis"]["spend"], value=formatted_spend)
            with col3:
                st.metric(label=texts["kpis"]["carbon"], value=formatted_carbon)
            with col4:
                st.metric(
                    label=texts["kpis"]["recycling"],
                    value=f"{v_rate}%",
                    delta=f"{v_rate - esg_target:.2f}% vs Meta ({esg_target}%)",
                )

            st.markdown(
                HTML_METRIC_CARD.format(
                    bg_card=THEME_COLORS["bg_card"],
                    border_color=audit_color,
                    mt=0,
                    mb=25,
                    label=texts["graphs"]["audit"],
                    val_color=audit_color,
                    val_size=24,
                    val_weight=900,
                    value=audit_status,
                ),
                unsafe_allow_html=True,
            )

            row1_col1, row1_col2 = st.columns(2)
            with row1_col1:
                df_throughput = engine.get_throughput_data(
                    data_path, selected_branch, selected_categories, selected_months
                )
                if not df_throughput.empty:
                    df_throughput["Month_Label"] = df_throughput["Month"].apply(
                        lambda x: texts["months"][x]
                    )
                    fig_through = px.line(
                        df_throughput,
                        x="Month_Label",
                        y="Total_Weight",
                        title=texts["graphs"]["throughput"],
                        labels={
                            "Month_Label": texts["cols"]["date"],
                            "Total_Weight": texts["cols"]["weight"],
                        },
                        markers=True,
                        color_discrete_sequence=[THEME_COLORS["primary"]],
                    )
                    fig_through.update_layout(template="plotly_dark")
                    apply_standard_layout(fig_through)
                    fig_through.update_yaxes(tickformat=formats["mass"])
                    st.plotly_chart(
                        fig_through,
                        use_container_width=True,
                        key=f"view_one_throughput_chart_{selected_branch}",
                    )

            with row1_col2:
                df_mix = engine.get_material_mix(
                    data_path, selected_branch, selected_categories, selected_months
                )
                if not df_mix.empty:
                    df_mix["Category_Label"] = df_mix["Category"].map(
                        texts["categories"]
                    )
                    fig_mix = px.pie(
                        df_mix,
                        names="Category_Label",
                        values="Total_Weight",
                        title=texts["graphs"]["mix"],
                        hole=0.4,
                        color_discrete_sequence=CHART_PALETTE,
                    )
                    fig_mix.update_layout(
                        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)"
                    )
                    fig_mix.update_traces(texttemplate="%{percent:.2%}")
                    st.plotly_chart(
                        fig_mix,
                        use_container_width=True,
                        key=f"view_one_mix_chart_{selected_branch}",
                    )

            st.markdown("---")
            row2_col1, row2_col2 = st.columns([1.5, 1])
            with row2_col1:
                df_corr = engine.get_financial_correlation(
                    data_path, selected_branch, selected_categories, selected_months
                )
                if not df_corr.empty:
                    df_corr["Category_Label"] = df_corr["Category"].map(
                        texts["categories"]
                    )
                    fig_scale = px.scatter(
                        df_corr,
                        x="Weight (Tons)",
                        y="Freight_Cost",
                        color="Category_Label",
                        title=texts["graphs"]["scale"],
                        labels={
                            "Weight (Tons)": texts["cols"]["weight"],
                            "Freight_Cost": texts["cols"]["total_cost"],
                            "Category_Label": texts["cols"]["category"],
                        },
                        color_discrete_sequence=CHART_PALETTE,
                    )
                    fig_scale.update_layout(template="plotly_dark")
                    apply_standard_layout(fig_scale)
                    fig_scale.update_xaxes(tickformat=formats["mass"])
                    fig_scale.update_yaxes(tickformat=",.2f")
                    st.plotly_chart(
                        fig_scale,
                        use_container_width=True,
                        key=f"view_one_scale_chart_{selected_branch}",
                    )

            with row2_col2:
                st.markdown(
                    HTML_SECTION_TITLE.format(
                        mt=35, mb=20, title=texts["cols"]["branch"].upper()
                    ),
                    unsafe_allow_html=True,
                )
                con_df = pd.DataFrame(
                    {
                        "Métrica": [
                            texts["kpis"]["mass"],
                            texts["kpis"]["spend"],
                            texts["kpis"]["recycling"],
                            texts["kpis"]["efficiency"],
                        ],
                        "Valor": [
                            formatted_mass,
                            formatted_spend,
                            f"{v_rate}%",
                            formatted_efficiency,
                        ],
                    }
                )
                st.dataframe(con_df, use_container_width=True, hide_index=True)

    # ==========================================
    # PAGE 2: INTERNAL BENCHMARKING
    # ==========================================
    if tab_compare is not None:
        with tab_compare:
            st.markdown(f"### {texts['tabs']['compare']}")

            with st.expander(texts["ui_labels"]["filter_units_expander"]):
                scope_options = [
                    texts["ui_labels"]["scope_all"],
                    texts["ui_labels"]["scope_manual"],
                ]
                comparison_scope = st.radio(
                    label=texts["ui_labels"]["comparison_scope_label"],
                    options=scope_options,
                    horizontal=True,
                    key="benchmarking_scope_toggle",
                )
                if comparison_scope == scope_options[1]:
                    selected_branches_to_compare = st.multiselect(
                        label=texts["ui_labels"]["multiselect_label"],
                        options=available_branches,
                        default=available_branches[:2],
                        label_visibility="collapsed",
                        key="benchmarking_manual_multiselect",
                    )
                else:
                    selected_branches_to_compare = available_branches

            st.markdown("---")

            if selected_branches_to_compare:
                df_compare = df_export_raw[
                    df_export_raw["Branch"].isin(selected_branches_to_compare)
                ]
            else:
                df_compare = df_export_raw

            if df_compare.empty:
                st.markdown(
                    HTML_INFO_BOX.format(
                        bg_card=THEME_COLORS["bg_card"],
                        msg=texts["ui_labels"]["no_data_compare"],
                    ),
                    unsafe_allow_html=True,
                )
            else:
                comp_row1_col1, comp_row1_col2 = st.columns(2)
                with comp_row1_col1:
                    fig_comp_mass = px.bar(
                        df_compare,
                        x="Total_Mass",
                        y="Branch",
                        orientation="h",
                        title=texts["graphs"]["comp_mass"],
                        labels={
                            "Total_Mass": texts["cols"]["weight"],
                            "Branch": texts["cols"]["branch"],
                        },
                        color="Total_Mass",
                        color_continuous_scale=px.colors.sequential.Blues,
                    )
                    fig_comp_mass.update_layout(
                        template="plotly_dark",
                        yaxis={"categoryorder": "total ascending"},
                    )
                    apply_standard_layout(fig_comp_mass)
                    fig_comp_mass.update_xaxes(tickformat=formats["mass"])
                    st.plotly_chart(
                        fig_comp_mass,
                        use_container_width=True,
                        key="comp_mass_chart_static",
                    )

                with comp_row1_col2:
                    fig_comp_efficiency = px.bar(
                        df_compare,
                        x="Relative_Cost_T_KM",
                        y="Branch",
                        orientation="h",
                        title=texts["graphs"]["comp_spend"],
                        labels={
                            "Relative_Cost_T_KM": texts["kpis"]["efficiency"],
                            "Branch": texts["cols"]["branch"],
                        },
                        color="Relative_Cost_T_KM",
                        color_continuous_scale=px.colors.sequential.YlOrRd,
                    )
                    fig_comp_efficiency.update_layout(
                        template="plotly_dark",
                        yaxis={"categoryorder": "total ascending"},
                    )
                    apply_standard_layout(fig_comp_efficiency)
                    fig_comp_efficiency.update_xaxes(tickformat=",.2f")
                    st.plotly_chart(
                        fig_comp_efficiency,
                        use_container_width=True,
                        key="comp_efficiency_chart_static",
                    )

                st.markdown("---")

                st.markdown(
                    HTML_SECTION_TITLE.format(
                        mt=0, mb=15, title=texts["graphs"]["map_title"]
                    ),
                    unsafe_allow_html=True,
                )
                df_geo, hq_city_name = engine.get_geo_routing_data(
                    data_path, selected_categories, selected_months
                )

                render_logistics_map(df_geo, hq_city_name)

                st.markdown("---")

                st.markdown(
                    HTML_SECTION_TITLE.format(
                        mt=15, mb=15, title=texts["pdf"]["sec_audit"].upper()
                    ),
                    unsafe_allow_html=True,
                )

                if df_outliers_live.empty:
                    msg = texts["ui_labels"]["audit_ok_msg"]
                    st.markdown(
                        HTML_ALERT_BOX.format(
                            bg_color=THEME_COLORS["bg_success_alpha"],
                            border_color=THEME_COLORS["secondary"],
                            text_color=THEME_COLORS["border"],
                            text_weight=500,
                            msg=msg,
                        ),
                        unsafe_allow_html=True,
                    )
                else:
                    msg = texts["ui_labels"]["audit_alert_msg"].format(
                        count=len(df_outliers_live)
                    )
                    st.markdown(
                        HTML_ALERT_BOX.format(
                            bg_color=THEME_COLORS["bg_alert_alpha"],
                            border_color=THEME_COLORS["alert"],
                            text_color=THEME_COLORS["text_alert_light"],
                            text_weight=600,
                            msg=msg,
                        ),
                        unsafe_allow_html=True,
                    )

                    df_view_outliers = df_outliers_live.copy()
                    df_view_outliers.columns = [
                        texts["cols"]["id"],
                        texts["cols"]["branch"],
                        texts["cols"]["category"],
                        texts["kpis"]["mass"].title(),
                        texts["cols"]["total_cost"],
                        texts["kpis"]["efficiency"],
                    ]
                    st.dataframe(
                        df_view_outliers, use_container_width=True, hide_index=True
                    )

                st.markdown("---")

                df_compare["Compliant"] = df_compare["Branch_V_Rate"].apply(
                    lambda x: (
                        texts["status"]["ok"]
                        if x >= esg_target
                        else texts["status"]["fail"]
                    )
                )
                fig_comp_audit = px.bar(
                    df_compare,
                    x="Branch_V_Rate",
                    y="Branch",
                    orientation="h",
                    color="Compliant",
                    title=texts["graphs"]["comp_audit"],
                    labels={
                        "Branch_V_Rate": texts["kpis"]["recycling"],
                        "Branch": texts["cols"]["branch"],
                        "Compliant": "Status",
                    },
                    color_discrete_map={
                        texts["status"]["ok"]: THEME_COLORS["secondary"],
                        texts["status"]["fail"]: THEME_COLORS["alert"],
                    },
                )

                fig_comp_audit.add_vline(
                    x=float(esg_target),
                    line_dash="dash",
                    line_color=THEME_COLORS["accent"],
                    line_width=2.5,
                )
                fig_comp_audit.add_vrect(
                    x0=0,
                    x1=float(esg_target),
                    fillcolor=THEME_COLORS["bg_alert_alpha_light"],
                    layer="below",
                    line_width=0,
                )

                fig_comp_audit.update_layout(
                    template="plotly_dark", yaxis={"categoryorder": "total ascending"}
                )
                apply_standard_layout(fig_comp_audit)
                fig_comp_audit.update_xaxes(tickformat=formats["percent"])
                st.plotly_chart(
                    fig_comp_audit,
                    use_container_width=True,
                    key="comp_audit_chart_static",
                )


if __name__ == "__main__":
    main()
