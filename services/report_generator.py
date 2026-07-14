import os
from datetime import datetime


class ReportGenerator:

    @staticmethod
    def generate_text_report(report_data):
        lines = []

        lines.append("=" * 70)
        lines.append("               DATA ANALYSIS REPORT")
        lines.append("=" * 70)
        lines.append(f"  File          : {report_data['filename']}")
        lines.append(f"  Generated     : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 70)

        lines.append("")
        lines.append("OVERVIEW")
        lines.append("-" * 70)
        lines.append(f"  Total Rows        : {report_data['total_rows']:,}")
        lines.append(f"  Total Columns     : {report_data['total_columns']}")
        lines.append(f"  Numeric Columns   : {report_data['numeric_columns']}")
        lines.append(f"  Text Columns      : {report_data['text_columns']}")
        lines.append("")

        lines.append("COLUMN ANALYSIS")
        lines.append("-" * 70)

        for col in report_data["columns"]:
            lines.append("")
            lines.append(f"  [{col['name']}]  (Type: {col['type']})")
            lines.append(f"    Total Values      : {col['total_count']}")
            lines.append(f"    Non-Empty Values  : {col['non_empty_count']}")
            lines.append(f"    Missing Values    : {col['missing_count']}")
            lines.append(f"    Unique Values     : {col['unique_count']}")

            if col["type"] == "numeric" and "min" in col:
                lines.append(f"    Minimum           : {col['min']:.2f}")
                lines.append(f"    Maximum           : {col['max']:.2f}")
                lines.append(f"    Sum               : {col['sum']:.2f}")
                lines.append(f"    Mean (Average)    : {col['mean']:.2f}")
                lines.append(f"    Median            : {col['median']:.2f}")
                lines.append(f"    Std. Deviation    : {col['std_dev']:.2f}")
                lines.append(f"    Range             : {col['range']:.2f}")

            elif col["type"] == "text" and col.get("most_common"):
                lines.append("    Top Values        :")
                for value, count in col["most_common"]:
                    lines.append(f"      - {value} ({count} times)")

        lines.append("")
        lines.append("=" * 70)
        lines.append("               END OF REPORT")
        lines.append("=" * 70)

        return "\n".join(lines)

    @staticmethod
    def generate_html_report(report_data):
        html = []
        html.append("<!DOCTYPE html>")
        html.append("<html lang='en'>")
        html.append("<head>")
        html.append("  <meta charset='UTF-8'>")
        html.append("  <meta name='viewport' content='width=device-width, initial-scale=1'>")
        html.append(f"  <title>Data Report - {report_data['filename']}</title>")
        html.append("  <style>")
        html.append("    @keyframes crt-flicker { 0% { opacity: 0.97; } 50% { opacity: 1; } 100% { opacity: 0.98; } }")
        html.append("    body { font-family: 'Consolas', 'Courier New', monospace; background: #010A03; margin: 0; padding: 30px; color: #33FF66; animation: crt-flicker 4s infinite; }")
        html.append("    .container { max-width: 900px; margin: 0 auto; background: #000000; padding: 40px; border: 1px solid #0F4D1F; box-shadow: 0 0 25px rgba(0,255,65,0.15); position: relative; }")
        html.append("    .container::before { content: ''; position: absolute; inset: 0; pointer-events: none; background: repeating-linear-gradient(rgba(0,0,0,0) 0px, rgba(0,0,0,0) 2px, rgba(0,0,0,0.25) 3px); }")
        html.append("    h1 { color: #00FF41; margin-bottom: 5px; border-bottom: 3px solid #00FF41; padding-bottom: 15px; text-shadow: 0 0 8px rgba(0,255,65,0.6); letter-spacing: 1px; }")
        html.append("    h1::before { content: '> '; }")
        html.append("    h2 { color: #00FF41; margin-top: 35px; border-left: 4px solid #00FF41; padding-left: 12px; }")
        html.append("    h2::before { content: '[ '; } h2::after { content: ' ]'; }")
        html.append("    .meta { color: #2F8F52; font-size: 13px; margin-bottom: 20px; }")
        html.append("    .overview { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }")
        html.append("    .card { background: #03150B; padding: 20px; border: 1px solid #0F4D1F; border-left: 4px solid #00FF41; }")
        html.append("    .card-label { color: #2F8F52; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; }")
        html.append("    .card-value { color: #00FF41; font-size: 28px; font-weight: bold; margin-top: 5px; text-shadow: 0 0 6px rgba(0,255,65,0.5); }")
        html.append("    .column-block { background: #010A03; padding: 20px; margin: 15px 0; border: 1px solid #0F4D1F; }")
        html.append("    .column-name { color: #00FF41; font-size: 18px; font-weight: bold; margin-bottom: 10px; }")
        html.append("    .badge { display: inline-block; padding: 3px 10px; border-radius: 2px; font-size: 11px; font-weight: bold; margin-left: 8px; border: 1px solid currentColor; }")
        html.append("    .badge-numeric { background: #00251A; color: #33FFC9; }")
        html.append("    .badge-text { background: #242000; color: #CFFF04; }")
        html.append("    .badge-date { background: #1A0026; color: #C77DFF; }")
        html.append("    table { width: 100%; border-collapse: collapse; margin-top: 10px; }")
        html.append("    td { padding: 8px 12px; border-bottom: 1px solid #0F4D1F; }")
        html.append("    td:first-child { color: #2F8F52; width: 40%; }")
        html.append("    td:last-child { font-weight: bold; color: #33FF66; }")
        html.append("    .footer { text-align: center; color: #2F8F52; margin-top: 40px; padding-top: 20px; border-top: 1px solid #0F4D1F; font-size: 12px; }")
        html.append("    .top-value-count { color: #2F8F52; font-style: normal; }")
        html.append("  </style>")
        html.append("</head>")
        html.append("<body>")
        html.append("  <div class='container'>")
        html.append("    <h1>Data Analysis Report</h1>")
        html.append(f"    <div class='meta'>File: <strong>{report_data['filename']}</strong> &nbsp;|&nbsp; ")
        html.append(f"    Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>")
        html.append("    <h2>Overview</h2>")
        html.append("    <div class='overview'>")
        html.append(f"      <div class='card'><div class='card-label'>Total Rows</div><div class='card-value'>{report_data['total_rows']:,}</div></div>")
        html.append(f"      <div class='card'><div class='card-label'>Total Columns</div><div class='card-value'>{report_data['total_columns']}</div></div>")
        html.append(f"      <div class='card'><div class='card-label'>Numeric Columns</div><div class='card-value'>{report_data['numeric_columns']}</div></div>")
        html.append(f"      <div class='card'><div class='card-label'>Text Columns</div><div class='card-value'>{report_data['text_columns']}</div></div>")
        html.append("    </div>")
        html.append("    <h2>Column Analysis</h2>")
        for col in report_data["columns"]:
            badge_class = f"badge-{col['type']}"
            html.append("    <div class='column-block'>")
            html.append(f"      <div class='column-name'>{col['name']}<span class='badge {badge_class}'>{col['type'].upper()}</span></div>")
            html.append("      <table>")
            html.append(f"        <tr><td>Total Values</td><td>{col['total_count']}</td></tr>")
            html.append(f"        <tr><td>Non-Empty Values</td><td>{col['non_empty_count']}</td></tr>")
            html.append(f"        <tr><td>Missing Values</td><td>{col['missing_count']}</td></tr>")
            html.append(f"        <tr><td>Unique Values</td><td>{col['unique_count']}</td></tr>")

            if col["type"] == "numeric" and "min" in col:
                html.append(f"        <tr><td>Minimum</td><td>{col['min']:.2f}</td></tr>")
                html.append(f"        <tr><td>Maximum</td><td>{col['max']:.2f}</td></tr>")
                html.append(f"        <tr><td>Sum</td><td>{col['sum']:.2f}</td></tr>")
                html.append(f"        <tr><td>Mean (Average)</td><td>{col['mean']:.2f}</td></tr>")
                html.append(f"        <tr><td>Median</td><td>{col['median']:.2f}</td></tr>")
                html.append(f"        <tr><td>Standard Deviation</td><td>{col['std_dev']:.2f}</td></tr>")
                html.append(f"        <tr><td>Range</td><td>{col['range']:.2f}</td></tr>")

            elif col["type"] == "text" and col.get("most_common"):
                top_str = "<br>".join([f"{v} <em class='top-value-count'>({c} times)</em>" for v, c in col["most_common"]])
                html.append(f"        <tr><td>Top Values</td><td>{top_str}</td></tr>")

            html.append("      </table>")
            html.append("    </div>")

        html.append("    <div class='footer'>Generated by Data Report Generator</div>")
        html.append("  </div>")
        html.append("</body>")
        html.append("</html>")

        return "\n".join(html)

    @staticmethod
    def save_text_report(report_data, output_folder):
        os.makedirs(output_folder, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{timestamp}.txt"
        filepath = os.path.join(output_folder, filename)

        content = ReportGenerator.generate_text_report(report_data)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath

    @staticmethod
    def save_html_report(report_data, output_folder):
        os.makedirs(output_folder, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{timestamp}.html"
        filepath = os.path.join(output_folder, filename)

        content = ReportGenerator.generate_html_report(report_data)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath
