import io
import os
import math
import base64
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from weasyprint import HTML
from i18n import I18N, format_number, THEME_COLORS, CHART_PALETTE

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Inter", "Helvetica", "Arial"],
        "grid.color": THEME_COLORS["text_primary"],
        "grid.alpha": 0.12,
        "text.color": THEME_COLORS["text_primary"],
        "axes.facecolor": THEME_COLORS["text"],
        "axes.labelcolor": THEME_COLORS["text_secondary"],
        "xtick.color": THEME_COLORS["text_muted"],
        "ytick.color": THEME_COLORS["text_muted"],
    }
)


def _get_row_bg(idx, is_alert=False):
    if is_alert:
        return THEME_COLORS["bg_zebra_alert"] if idx % 2 == 0 else THEME_COLORS["text"]
    return THEME_COLORS["bg_zebra_normal"] if idx % 2 == 0 else THEME_COLORS["text"]


def _build_kpi_card(title, value, border_color):
    return f"""<td class="kpi-card-cell-wrapper" style="width: 32%;">
        <div class="kpi-card-content" style="border-top: 4px solid {border_color};">
            <div class="kpi-title-text">{title}</div>
            <div class="kpi-value-text">{value}</div>
        </div>
    </td>"""


def _fig_to_base64(fig):
    """
    Função utilitária privada para normalizar a exportação de figuras Matplotlib.
    Aplica o layout restrito, salva em buffer de memória, codifica em Base64
    e limpa a RAM fechando a figura.
    """
    plt.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=220, bbox_inches="tight", transparent=True)
    plt.close(fig)
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('utf-8')}"


CHART_LABEL_SIZE = 6.5
CHART_TICK_SIZE = 6
CHART_LEGEND_SIZE = 6


def _apply_axes_styling(ax, *, grid_axis="both", grid_alpha=0.5):
    ax.tick_params(labelsize=CHART_TICK_SIZE, colors=THEME_COLORS["text_muted"])

    ax.grid(True, axis=grid_axis, linestyle="--", alpha=grid_alpha)

    sns.despine(left=True, bottom=True)


def _generate_pie_chart(df_mix, current_lang):
    colors = CHART_PALETTE
    fig, ax = plt.subplots(figsize=(4.0, 1.8), subplot_kw=dict(aspect="equal"))

    if df_mix is not None and not df_mix.empty:
        total_weight = df_mix["Total_Weight"].sum()
        df_mix_copy = df_mix.copy()
        df_mix_copy["percentage"] = (df_mix_copy["Total_Weight"] / total_weight) * 100

        legend_labels = []
        for _, row in df_mix_copy.iterrows():
            cat_name = I18N[current_lang]["categories"].get(
                row["Category"], row["Category"]
            )
            legend_labels.append(f"{cat_name} ({row['percentage']:.1f}%)")

        sizes = df_mix_copy["Total_Weight"].tolist()
        wedges, _ = ax.pie(
            sizes,
            startangle=90,
            colors=colors[: len(sizes)],
            wedgeprops=dict(width=0.35, edgecolor="w", linewidth=1.5),
        )
        ax.legend(
            wedges,
            legend_labels,
            loc="center left",
            bbox_to_anchor=(0.95, 0.5),
            prop={"size": 6.5, "weight": "600"},
            frameon=False,
        )

    return _fig_to_base64(fig)


def _generate_throughput_chart(df_throughput, current_lang):
    fig, ax = plt.subplots(figsize=(7.6, 1.8))
    if df_throughput is not None and not df_throughput.empty:
        df_copy = df_throughput.copy()
        df_copy["Month_Label"] = df_copy["Month"].apply(
            lambda x: I18N[current_lang]["months"].get(x, x)
        )
        ax.plot(
            df_copy["Month_Label"],
            df_copy["Total_Weight"],
            marker="o",
            color=THEME_COLORS["primary"],
            linewidth=2,
            markersize=4,
        )
        ax.fill_between(
            df_copy["Month_Label"],
            df_copy["Total_Weight"],
            color=THEME_COLORS["primary"],
            alpha=0.1,
        )

    ax.set_ylabel(
        I18N[current_lang]["axes"]["mass_t"], fontsize=CHART_LABEL_SIZE, weight="600"
    )

    _apply_axes_styling(ax, grid_alpha=0.5)

    return _fig_to_base64(fig)


def _generate_scatter_chart(df_corr, current_lang):
    fig, ax = plt.subplots(figsize=(7.6, 2.0))
    if df_corr is not None and not df_corr.empty:
        df_copy = df_corr.copy()
        df_copy["Category_Label"] = df_copy["Category"].map(
            I18N[current_lang]["categories"]
        )
        sns.scatterplot(
            data=df_copy,
            x="Weight (Tons)",
            y="Freight_Cost",
            hue="Category_Label",
            palette=CHART_PALETTE,
            s=30,
            alpha=0.85,
            ax=ax,
            edgecolor="none",
            zorder=3,
        )

    ax.set_xlabel(
        I18N[current_lang]["axes"]["weight_tons"],
        fontsize=CHART_LABEL_SIZE,
        weight="600",
    )
    ax.set_ylabel(
        I18N[current_lang]["axes"]["freight_cost"],
        fontsize=CHART_LABEL_SIZE,
        weight="600",
    )
    _apply_axes_styling(ax, grid_alpha=0.4)
    ax.legend(
        prop={"size": CHART_LEGEND_SIZE, "weight": "600"},
        loc="upper left",
        bbox_to_anchor=(1.01, 1.0),
        frameon=True,
        facecolor=THEME_COLORS["text"],
        framealpha=0.9,
    )

    return _fig_to_base64(fig)


def _generate_compliance_bar_chart(df_compare, esg_target, current_lang):
    fig, ax = plt.subplots(figsize=(5.6, 1.2))
    df_sorted = df_compare.sort_values(by="Branch_V_Rate", ascending=True)
    colors = [
        THEME_COLORS["secondary"] if val >= esg_target else THEME_COLORS["alert"]
        for val in df_sorted["Branch_V_Rate"]
    ]
    ax.barh(
        df_sorted["Branch"],
        df_sorted["Branch_V_Rate"],
        color=colors,
        height=0.42,
        edgecolor="none",
    )

    ax.axvline(
        x=esg_target, color=THEME_COLORS["accent"], linestyle="--", linewidth=1.2
    )
    ax.set_xlabel(
        I18N[current_lang]["axes"]["recycling_rate"],
        fontsize=CHART_LABEL_SIZE,
        weight="600",
    )
    _apply_axes_styling(ax, grid_axis="x", grid_alpha=0.5)

    return _fig_to_base64(fig)


def generate_csv_report(df_raw, current_lang):
    if df_raw.empty:
        return "".encode("utf-8")

    df_formatted = df_raw.copy()
    df_formatted["Total_Mass"] = df_formatted["Total_Mass"].round(2)
    df_formatted["Total_Spend"] = df_formatted["Total_Spend"].round(2)
    df_formatted["Relative_Cost_T_KM"] = df_formatted["Relative_Cost_T_KM"].round(4)

    lang_dict = I18N[current_lang]
    col_map = {
        "Branch": lang_dict["cols"]["branch"],
        "Total_Mass": lang_dict["kpis"]["mass"],
        "Total_Spend": lang_dict["kpis"]["spend"],
        "Branch_V_Rate": lang_dict["kpis"]["recycling"],
        "Relative_Cost_T_KM": lang_dict["kpis"]["efficiency"],
    }

    df_formatted.rename(columns=col_map, inplace=True)
    return df_formatted.to_csv(index=False).encode("utf-8")


def generate_full_transaction_report(df_full, current_lang):
    if df_full.empty:
        return "".encode("utf-8")

    lang_dict = I18N[current_lang]
    df_export = df_full.copy()

    df_export["material_category"] = df_export["material_category"].apply(
        lambda x: lang_dict["categories"].get(x, x)
    )
    df_export["disposal_type"] = df_export["disposal_type"].apply(
        lambda x: lang_dict["disposal_types"].get(x, x)
    )
    df_export["is_audit_outlier"] = df_export["is_audit_outlier"].map(
        {"SIM": lang_dict["audit_vals"]["yes"], "NAO": lang_dict["audit_vals"]["no"]}
    )

    col_map = {
        "disposal_id": lang_dict["cols"]["id"],
        "record_date": lang_dict["cols"]["date"],
        "branch_name": lang_dict["cols"]["branch"],
        "material_category": lang_dict["cols"]["category"],
        "disposal_type": lang_dict["cols"]["disposal"],
        "weight_tons": lang_dict["cols"]["weight"],
        "distance_km": lang_dict["cols"]["distance"],
        "cost_per_km": lang_dict["cols"]["cost_km"],
        "total_freight_cost": lang_dict["cols"]["total_cost"],
        "destination_hq": "Hub",
        "unit_cost_t_km": lang_dict["cols"]["relative_cost"],
        "is_audit_outlier": lang_dict["cols"]["audit_alert"],
    }

    df_export.rename(columns=col_map, inplace=True)
    return df_export.to_csv(index=False).encode("utf-8")


def generate_pdf_report(
    df_compare,
    df_outliers,
    kpis,
    metadata,
    current_lang="pt",
    quality="basic",
    df_mix=None,
    df_throughput=None,
    df_corr=None,
):
    lang_tokens = I18N[current_lang]["pdf"]
    ui_tokens = I18N[current_lang]["graphs"]

    lbl_id = "ID"
    lbl_branch = lang_tokens["th_branch"]
    lbl_mass = lang_tokens["th_mass"]
    lbl_spend = lang_tokens["th_spend"]
    lbl_cost_tkm = lang_tokens["th_cost_tkm"]
    lbl_relative_cost = lang_tokens["th_cost"]

    mass_val = f"{format_number(kpis['total_mass'], current_lang)} T"
    spend_val = format_number(kpis["total_spend"], current_lang, is_money=True)
    compliance_val = f"{kpis['v_rate']:.1f}%"
    data_year = datetime.now().year - 1

    month_labels = [I18N[current_lang]["months"][m] for m in metadata["months"]]
    period_string = (
        f"{month_labels[0]} - {month_labels[-1]} / {data_year}"
        if len(month_labels) > 1
        else f"{month_labels[0]} / {data_year}"
    )

    cat_strings = [
        I18N[current_lang]["categories"].get(c, c) for c in metadata["categories"]
    ]
    categories_string = ", ".join(cat_strings)

    kpi_cards_html = f"""<tr>
        {_build_kpi_card(lang_tokens['kpi_mass'], mass_val, THEME_COLORS['success_dark'])}
        <td style="width: 2%; border: none;"></td>
        {_build_kpi_card(lang_tokens['kpi_spend'], spend_val, THEME_COLORS['kpi_spend_border'])}
        <td style="width: 2%; border: none;"></td>
        {_build_kpi_card(lang_tokens['kpi_compliance'], compliance_val, THEME_COLORS['kpi_compliance_border'])}
    </tr>"""

    table_rows_html = ""
    for idx, row in df_compare.iterrows():
        bg_style = f"background-color: {_get_row_bg(idx)};"
        val_cost_raw = row["Relative_Cost_T_KM"]
        formatted_cost = (
            "-"
            if pd.isna(val_cost_raw) or math.isnan(val_cost_raw) or val_cost_raw == 0
            else f"{val_cost_raw:.4f}"
        )
        table_rows_html += f'<tr style="{bg_style}">'
        table_rows_html += f'<td class="data-cell" style="text-align: left; font-weight: 600;">{row["Branch"]}</td>'
        table_rows_html += f'<td class="data-cell" style="text-align: right;">{format_number(row["Total_Mass"], current_lang)} T</td>'
        table_rows_html += f'<td class="data-cell" style="text-align: right;">{format_number(row["Total_Spend"], current_lang, is_money=True)}</td>'
        table_rows_html += f'<td class="data-cell font-tech" style="text-align: right; font-weight: 700; color: {THEME_COLORS["success_dark"]};">{formatted_cost}</td>'
        table_rows_html += "</tr>"

    outliers_html = ""
    if not df_outliers.empty:
        outlier_rows = ""
        for idx, row in df_outliers.head(5).iterrows():
            bg_style = f"background-color: {_get_row_bg(idx, is_alert=True)};"
            col_cost_name = (
                "unit_cost"
                if "unit_cost" in row
                else ("Custo T.KM" if "Custo T.KM" in row else df_outliers.columns[-1])
            )
            col_id_name = "id" if "id" in row else "ID"
            col_branch_name = (
                "branch"
                if "branch" in row
                else (
                    "Filial / Branch"
                    if "Filial / Branch" in row
                    else df_outliers.columns[1]
                )
            )
            col_weight_name = (
                "weight"
                if "weight" in row
                else ("Massa (T)" if "Massa (T)" in row else df_outliers.columns[3])
            )
            col_freight_name = (
                "freight_cost"
                if "freight_cost" in row
                else ("Custo Frete" if "Custo Frete" in row else df_outliers.columns[4])
            )
            val_outlier_cost = row[col_cost_name]
            formatted_outlier_cost = (
                "-"
                if pd.isna(val_outlier_cost)
                or math.isnan(val_outlier_cost)
                or val_outlier_cost == 0
                else f"{val_outlier_cost:.4f}"
            )
            outlier_rows += f'<tr style="{bg_style}">'
            outlier_rows += f'<td class="data-cell font-tech" style="width: 15%; text-align: left; color: {THEME_COLORS["alert_dark"]}; font-weight: 700;">{row[col_id_name]}</td>'
            outlier_rows += f'<td class="data-cell" style="width: 25%; text-align: left;">{row[col_branch_name]}</td>'
            outlier_rows += f'<td class="data-cell" style="width: 15%; text-align: right;">{format_number(row[col_weight_name], current_lang)} T</td>'
            outlier_rows += f'<td class="data-cell" style="width: 20%; text-align: right;">{format_number(row[col_freight_name], current_lang, is_money=True)}</td>'
            outlier_rows += f'<td class="data-cell font-tech" style="width: 25%; text-align: right; font-weight: 700; color: {THEME_COLORS["alert_dark"]};">{formatted_outlier_cost}</td>'
            outlier_rows += "</tr>"

        outliers_html = f"""<div class="card-table-container" style="margin-top: 5px; page-break-inside: avoid;">
            <div class="section-title-alert">{lang_tokens['sec_audit']}</div>
            <table class="data-table">
                <thead>
                    <tr>
                        <th style="width: 15%; text-align: left; background-color: {THEME_COLORS["alert_dark"]}; border-top-left-radius: 6px; border-bottom-left-radius: 6px;">{lbl_id}</th>
                        <th style="width: 25%; text-align: left; background-color: {THEME_COLORS["alert_dark"]};">{lbl_branch}</th>
                        <th style="width: 15%; text-align: right; background-color: {THEME_COLORS["alert_dark"]};">{lbl_mass}</th>
                        <th style="width: 20%; text-align: right; background-color: {THEME_COLORS["alert_dark"]};">{lbl_spend}</th>
                        <th style="width: 25%; text-align: right; background-color: {THEME_COLORS["alert_dark"]}; border-top-right-radius: 6px; border-bottom-right-radius: 6px;">{lbl_cost_tkm}</th>
                    </tr>
                </thead>
                <tbody>{outlier_rows}</tbody>
            </table>
        </div>"""

    if quality == "basic":
        workspace_html = f"""<div class="card-table-container" style="margin-top: 15px;">
            <div class="section-title">{lang_tokens['sec_table']}</div>
            <table class="data-table">
                <thead>
                    <tr>
                        <th style="width: 28%; text-align: left; border-top-left-radius: 6px; border-bottom-left-radius: 6px;">{lbl_branch}</th>
                        <th style="width: 18%; text-align: right;">{lbl_mass}</th>
                        <th style="width: 22%; text-align: right;">{lbl_spend}</th>
                        <th style="width: 32%; text-align: right; border-top-right-radius: 6px; border-bottom-right-radius: 6px;">{lbl_relative_cost} (BRL/T.KM)</th>
                    </tr>
                </thead>
                <tbody>{table_rows_html}</tbody>
            </table>
        </div>"""
    else:
        img_pie = _generate_pie_chart(df_mix, current_lang)
        img_line = _generate_throughput_chart(df_throughput, current_lang)
        img_scatter = _generate_scatter_chart(df_corr, current_lang)
        img_bar_compliance = _generate_compliance_bar_chart(
            df_compare, 85, current_lang
        )

        carbon_val = f"{format_number(kpis['carbon_footprint'], current_lang)} kg"
        efficiency_tkm_val = format_number(
            kpis["t_km_efficiency"], current_lang, decimals=4
        )
        lbl_efficiency_index = lang_tokens["efficiency_index"]

        workspace_html = f"""<table style="width: 100%; border-collapse: collapse; border: none; margin: 15px 0 0 0; padding: 0; table-layout: fixed;">
            <tr>
                <td style="width: 54%; vertical-align: top; border: none; padding: 0;">
                    <div class="card-table-container" style="min-height: 235px; margin-right: 10px;">
                        <div class="section-title">{lang_tokens['sec_table']}</div>
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th style="text-align: left; border-top-left-radius: 4px; border-bottom-left-radius: 4px;">{lbl_branch.split(' ')[0]}</th>
                                    <th style="text-align: right;">{lbl_mass.split(' ')[0]}</th>
                                    <th style="text-align: right;">{lbl_spend.split(' ')[0]}</th>
                                    <th style="text-align: right; border-top-right-radius: 4px; border-bottom-right-radius: 4px;">{lbl_relative_cost.split(' ')[0]}</th>
                                </tr>
                            </thead>
                            <tbody>{table_rows_html}</tbody>
                        </table>
                    </div>
                </td>
                <td style="width: 46%; vertical-align: top; border: none; padding: 0;">
                    <div class="card-table-container" style="min-height: 235px; margin-left: 10px;">
                        <div class="section-title">{ui_tokens['mix']}</div>
                        <img src="{img_pie}" style="width: 100%; display: block; margin: 5px auto 0 auto;">
                        <div style="border-top: 1px dashed {THEME_COLORS['border']}; padding-top: 6px; margin-top: 10px;">
                            <div style="font-size: 7.5px; font-weight: 700; color: {THEME_COLORS['text_muted']}; text-transform: uppercase;">{I18N[current_lang]['kpis']['carbon']}</div>
                            <div style="font-size: 13px; font-weight: 800; color: {THEME_COLORS['text_primary']}; margin-top: 1px;">{carbon_val}</div>
                        </div>
                    </div>
                </td>
            </tr>
        </table>
        <div class="card-table-container" style="margin-top: 5px; min-height: 170px;">
            <div class="section-title">{ui_tokens['throughput']}</div>
            <img src="{img_line}" style="width: 100%; display: block; margin: 5px auto 0 auto;">
        </div>
        <div style="page-break-after: always;"></div>
        <table style="width: 100%; border-collapse: collapse; border: none; margin: 0; padding: 0; table-layout: fixed;">
            <tr>
                <td style="width: 100%; vertical-align: top; border: none; padding: 0;">
                    <div class="card-table-container" style="min-height: 120px; padding: 10px 12px;">
                        <div class="section-title">{ui_tokens['comp_audit']}</div>
                        <img src="{img_bar_compliance}" style="width: 100%; max-width: 580px; display: block; margin: 0 auto;">
                    </div>
                </td>
            </tr>
        </table>
        <div class="card-table-container" style="margin-top: 10px; page-break-inside: avoid;">
            <div class="section-title" style="border-left-color: {THEME_COLORS['accent']};">{ui_tokens['scale']}</div>
            <div style="width: 100%; text-align: center;">
                <img src="{img_scatter}" style="width: 100%; display: block;" alt="Escala Material Granular">
            </div>
            <div style="background-color: {THEME_COLORS['bg_highlight']}; border-left: 4px solid {THEME_COLORS['primary']}; padding: 10px 14px; border-radius: 4px; margin-top: 12px;">
                <table style="width: 100%; border-collapse: collapse; border: none; margin:0; padding:0;">
                    <tr>
                        <td style="font-size: 8px; font-weight: 700; color: {THEME_COLORS['text_secondary']}; text-transform: uppercase; border: none; padding: 0;">{lbl_efficiency_index}</td>
                        <td class="font-tech" style="font-size: 13px; font-weight: 800; color: {THEME_COLORS['text_highlight']}; text-align: right; border: none; padding: 0;">{efficiency_tkm_val} BRL / T.KM</td>
                    </tr>
                </table>
            </div>
        </div>"""

    template_path = os.path.join(
        os.path.dirname(__file__), "templates", "pdf_base.html"
    )
    with open(template_path, "r", encoding="utf-8") as f:
        html_template = f.read()

    replacements = {
        "{{TEXT_PRIMARY}}": THEME_COLORS["text_primary"],
        "{{TEXT}}": THEME_COLORS["text"],
        "{{BG_CARD}}": THEME_COLORS["bg_card"],
        "{{SUCCESS_DARK}}": THEME_COLORS["success_dark"],
        "{{TEXT_SECONDARY}}": THEME_COLORS["text_secondary"],
        "{{BORDER}}": THEME_COLORS["border"],
        "{{TEXT_MUTED}}": THEME_COLORS["text_muted"],
        "{{ALERT_DARK}}": THEME_COLORS["alert_dark"],
        "{{ALERT}}": THEME_COLORS["alert"],
        "{{PRIMARY}}": THEME_COLORS["primary"],
        "{{DOC_TITLE}}": lang_tokens["doc_title"],
        "{{DOC_SUB}}": lang_tokens["doc_sub"],
        "{{META_YEAR}}": lang_tokens["meta_year"],
        "{{DATA_YEAR}}": data_year,
        "{{META_PERIOD}}": lang_tokens["meta_period"],
        "{{PERIOD_STRING}}": period_string,
        "{{META_HUB}}": lang_tokens["meta_hub"],
        "{{HQ_DESTINATION}}": metadata["hq_destination"],
        "{{META_MATERIAL}}": lang_tokens["meta_material"],
        "{{CATEGORIES_STRING}}": categories_string,
        "{{KPI_MASS}}": lang_tokens["kpi_mass"],
        "{{MASS_VAL}}": mass_val,
        "{{KPI_SPEND}}": lang_tokens["kpi_spend"],
        "{{SPEND_VAL}}": spend_val,
        "{{KPI_COMPLIANCE}}": lang_tokens["kpi_compliance"],
        "{{COMPLIANCE_VAL}}": compliance_val,
        "{{KPI_CARDS_HTML}}": kpi_cards_html,
        "{{WORKSPACE_HTML}}": workspace_html,
        "{{OUTLIERS_HTML}}": outliers_html,
        "{{BG_META_BADGE}}": THEME_COLORS["bg_meta_badge"],
        "{{BORDER_META_BADGE}}": THEME_COLORS["border_meta_badge"],
        "{{SVG_FILL}}": THEME_COLORS["svg_fill"],
    }

    for placeholder, value in replacements.items():
        html_template = html_template.replace(placeholder, str(value))

    return HTML(string=html_template).write_pdf()
