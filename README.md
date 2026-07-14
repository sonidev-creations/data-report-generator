# Data Report Generator (GUI-Based)

---

## 1. Problem Statement

Design and build a **data analytics tool** in Python that reads any CSV file,
analyzes its contents, and generates a professional summary report — all through
a modern graphical interface.

**Core requirements:**

- Read any CSV file with a file browser dialog
- Auto-detect column types (numeric, text, date)
- Compute statistics: mean, median, min, max, standard deviation, unique counts, missing values
- Display data preview with tabular view
- Show summary cards with key metrics
- Generate report in two formats: plain text (`.txt`) and styled HTML
- Save reports to disk with timestamped filenames
- Handle errors gracefully (missing files, invalid data, encoding issues)

---

## 2. Flowchart

```mermaid
flowchart TD
    A([Start]):::startEnd --> B[Select CSV file via dialog]:::input
    B --> C[Parse CSV and detect column types]:::process
    C --> D[Analyze dataset:<br/>compute statistics per column]:::analyze
    D --> E{Generate report?}:::decision
    E -->|TXT| F[Save as .txt file]:::output
    E -->|HTML| G[Save as .html file]:::output
    F --> H([Done]):::startEnd
    G --> H

    classDef startEnd fill:#5F5E5A,stroke:#2C2C2A,color:#fff,stroke-width:2px
    classDef input fill:#B5D4F4,stroke:#185FA5,color:#042C53,stroke-width:1px
    classDef process fill:#B5D4F4,stroke:#185FA5,color:#042C53,stroke-width:1px
    classDef analyze fill:#9FE1CB,stroke:#0F6E56,color:#04342C,stroke-width:1px
    classDef decision fill:#FAC775,stroke:#854F0B,color:#412402,stroke-width:1px
    classDef output fill:#FAC775,stroke:#854F0B,color:#412402,stroke-width:1px
```

**Legend:** Gray = start/end · Blue = input & parsing · Green = analysis · Amber = report output

**Reading the flow:** The user picks a CSV file, the app parses it and auto-detects
column types, computes statistics, and lets the user choose whether to save the
report as text or HTML.

---

## 3. Algorithm

```
STEP 1  :  START the application

STEP 2  :  INITIALIZE main window
           → Build UI: toolbar, tabs (preview, summary, report), status bar
           → Disable report generation buttons until file loaded

STEP 3  :  ON "LOAD CSV" BUTTON CLICK
              3.1  Open file dialog, get file path
              3.2  Call CSVReader.read(filepath):
                   - Open file with UTF-8 encoding
                   - Extract headers from row 1
                   - Extract data rows
                   - Create Dataset object with all rows
              3.3  IF error → show status message and stop
              3.4  ELSE → continue to step 4

STEP 4  :  DETECT COLUMN TYPES (automatic)
           → For each column, check if 80%+ of values are numeric
           → If numeric → mark as NUMERIC
           → Else check for date patterns → mark as DATE
           → Else → mark as TEXT

STEP 5  :  ANALYZE DATASET
              5.1  For each column:
                   - Count total, non-empty, missing, unique values
              5.2  For NUMERIC columns, additionally compute:
                   - Min, Max, Sum
                   - Mean (average)
                   - Median (middle value)
                   - Standard deviation
                   - Range (max - min)
              5.3  For TEXT columns, additionally compute:
                   - Top 5 most frequent values with their counts
              5.4  Return combined report dictionary

STEP 6  :  UPDATE UI
              6.1  Fill preview tab with first 100 rows (Treeview)
              6.2  Fill summary tab with cards showing key metrics
              6.3  Fill report tab with formatted text preview
              6.4  Enable "Generate TXT" and "Generate HTML" buttons

STEP 7  :  ON "GENERATE TXT" BUTTON CLICK
              7.1  Build text report with headers, sections, statistics
              7.2  Save to reports/report_YYYYMMDD_HHMMSS.txt
              7.3  Show success message with file path

STEP 8  :  ON "GENERATE HTML" BUTTON CLICK
              8.1  Build HTML report with styled cards and tables
              8.2  Save to reports/report_YYYYMMDD_HHMMSS.html
              8.3  Show success message with file path

STEP 9  :  ON WINDOW CLOSE → END the application
```

---

## 4. Main Code (Python)

### Project Structure

```
data_report_generator/
│
├── main.py                    ← Entry point
├── config.py                  ← Constants (colors, fonts, sizes)
│
├── models/
│   ├── column.py              ← Column class with type detection
│   └── dataset.py             ← Dataset class (full CSV representation)
│
├── services/
│   ├── csv_reader.py          ← Read and parse CSV files
│   ├── analyzer.py            ← Compute statistics
│   └── report_generator.py    ← Generate TXT and HTML reports
│
├── ui/
│   └── main_window.py         ← Main GUI window
│
├── sample_data/
│   ├── sales_data.csv         ← Sample: 50 sales records
│   └── student_grades.csv     ← Sample: 30 student records
│
└── reports/                   ← Generated reports saved here
```

### Layer Responsibility

| Layer        | Responsibility                            | Files                                              |
|--------------|--------------------------------------------|-----------------------------------------------------|
| **Models**   | Define data shapes                        | `column.py`, `dataset.py`                          |
| **Services** | CSV reading, analysis, report generation  | `csv_reader.py`, `analyzer.py`, `report_generator.py` |
| **UI**       | GUI with tkinter                          | `main_window.py`                                    |
| **Config**   | All constants in one place                | `config.py`                                         |

Each layer depends only on the one below it. UI calls Services, Services use Models.

---

### Key Code Snippets

#### `models/column.py` — Automatic Type Detection

```python
class Column:
    TYPE_NUMERIC = "numeric"
    TYPE_TEXT = "text"
    TYPE_DATE = "date"

    def _detect_type(self):
        """Auto-detect if column is numeric, date, or text."""
        non_empty = [v for v in self.values if v is not None and str(v).strip()]
        if not non_empty:
            return Column.TYPE_TEXT

        numeric_count = 0
        for v in non_empty:
            try:
                float(str(v).replace(",", ""))
                numeric_count += 1
            except ValueError:
                pass

        if numeric_count / len(non_empty) >= 0.8:  # 80% threshold
            return Column.TYPE_NUMERIC
        return Column.TYPE_TEXT
```

> Iterates through values and checks how many can be converted to numbers.
> If 80% or more succeed, the column is classified as numeric.

#### `services/analyzer.py` — Statistical Analysis

```python
class Analyzer:
    @staticmethod
    def analyze_column(column):
        stats = {
            "name": column.name,
            "type": column.type,
            "total_count": len(column.values),
            "missing_count": column.get_missing_count(),
            "unique_count": column.get_unique_count(),
        }

        if column.type == Column.TYPE_NUMERIC:
            numbers = column.get_numeric_values()
            stats["min"] = min(numbers)
            stats["max"] = max(numbers)
            stats["mean"] = sum(numbers) / len(numbers)
            stats["median"] = Analyzer._calc_median(numbers)
            stats["std_dev"] = Analyzer._calc_std_dev(numbers, stats["mean"])
        return stats

    @staticmethod
    def _calc_median(numbers):
        sorted_nums = sorted(numbers)
        n = len(sorted_nums)
        mid = n // 2
        if n % 2 == 0:
            return (sorted_nums[mid - 1] + sorted_nums[mid]) / 2
        return sorted_nums[mid]
```

> All statistics calculated from scratch — no external libraries like pandas or numpy.
> Median handles both odd and even list lengths correctly.

#### `services/csv_reader.py` — Safe CSV Reading

```python
class CSVReader:
    @staticmethod
    def read(filepath):
        try:
            with open(filepath, "r", encoding="utf-8-sig", newline="") as file:
                reader = csv.reader(file)
                all_rows = list(reader)

            if not all_rows:
                return False, "The CSV file is empty."

            headers = [h.strip() for h in all_rows[0]]
            rows = all_rows[1:]
            dataset = Dataset(filepath, headers, rows)
            return True, dataset

        except FileNotFoundError:
            return False, f"File not found: {filepath}"
        except UnicodeDecodeError:
            return False, "Cannot decode file. Please save as UTF-8."
```

> Uses Python's built-in `csv` module. Returns `(success, result)` tuple —
> either a Dataset object or an error message. `utf-8-sig` handles Excel's BOM marker.

#### `services/report_generator.py` — Report Formatting

```python
class ReportGenerator:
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
```

> Timestamped filenames prevent overwriting. Uses `os.makedirs(exist_ok=True)`
> to create the reports folder automatically if it doesn't exist.

---

## 5. Output

### Sample CSV Input (`sales_data.csv`)

```csv
order_id,order_date,customer_name,product,category,quantity,unit_price,total_amount,region,payment_method
1001,2024-01-15,Alice Johnson,Wireless Mouse,Electronics,2,29.99,59.98,North,Credit Card
1002,2024-01-15,Bob Smith,USB Cable,Electronics,5,9.50,47.50,South,PayPal
1003,2024-01-16,Charlie Brown,Notebook,Stationery,10,4.25,42.50,East,Credit Card
...  (50 rows total)
```

### Generated Text Report

```
======================================================================
               DATA ANALYSIS REPORT
======================================================================
  File          : sales_data.csv
  Generated     : 2026-07-12 17:02:47
======================================================================

OVERVIEW
----------------------------------------------------------------------
  Total Rows        : 50
  Total Columns     : 10
  Numeric Columns   : 4
  Text Columns      : 5

COLUMN ANALYSIS
----------------------------------------------------------------------

  [order_id]  (Type: numeric)
    Total Values      : 50
    Non-Empty Values  : 50
    Missing Values    : 0
    Unique Values     : 50
    Minimum           : 1001.00
    Maximum           : 1050.00
    Sum               : 51275.00
    Mean (Average)    : 1025.50
    Median            : 1025.50
    Std. Deviation    : 14.43

  [product]  (Type: text)
    Total Values      : 50
    Non-Empty Values  : 50
    Missing Values    : 0
    Unique Values     : 7
    Top Values        :
      - Wireless Mouse (8 times)
      - USB Cable (7 times)
      - Notebook (7 times)
      - Coffee Mug (6 times)
      - Water Bottle (6 times)

  [category]  (Type: text)
    Total Values      : 50
    Non-Empty Values  : 50
    Unique Values     : 3
    Top Values        :
      - Electronics (20 times)
      - Home (17 times)
      - Stationery (13 times)

  [unit_price]  (Type: numeric)
    Minimum           : 4.25
    Maximum           : 49.99
    Mean (Average)    : 19.97
    Median            : 12.50
    Std. Deviation    : 14.68

======================================================================
               END OF REPORT
======================================================================
```

### Generated HTML Report

An HTML file with styled overview cards, badges for column types (numeric/text),
and clean tables — opens directly in any web browser.

### Generated Files

```
reports/
├── report_20260712_170258.txt
└── report_20260712_170258.html
```

---

## 6. Explanation

### 6.1 — Architecture Pattern

This project uses a **layered architecture**:

```
UI Layer        → tkinter (MainWindow with tabs)
Service Layer   → CSV reading, analysis, report generation
Model Layer     → Column (type detection), Dataset (rows + columns)
Config Layer    → Colors, fonts, sizes
```

Each layer only talks to the one directly below it. The UI never parses CSV
directly — it asks `CSVReader`. The reader never computes statistics — it
returns raw data that `Analyzer` processes.

### 6.2 — Data Structures Used

| Structure                | Where                        | Why                                            |
|---------------------------|-------------------------------|------------------------------------------------|
| **List** `[]`            | `Dataset.rows`, `Column.values` | Ordered collection of rows and cell values  |
| **Dictionary** `{}`       | Report data, top values counts | Flexible key-value structure                 |
| **Tuple** `(bool, result)`| Service returns              | Success flag + Dataset object or error message  |
| **Class objects**         | `Column`, `Dataset`          | Bundle data with methods (OOP)                 |
| **String constants**      | `Column.TYPE_NUMERIC` etc.   | Named constants prevent typos                  |

### 6.3 — Key Python Concepts Demonstrated

| Concept                       | Where Used                              | What It Does                                     |
|--------------------------------|------------------------------------------|--------------------------------------------------|
| OOP (Classes)                 | Column, Dataset, services                | Organizes code into reusable units              |
| Static methods (`@staticmethod`)| All service methods                    | Utility functions that don't need instance state |
| List comprehension            | Filtering non-empty values, top values   | Clean one-line filtering                        |
| Dictionary comprehension       | Building count maps in `_get_top_values`| Efficient value counting                        |
| `csv` module                   | `CSVReader.read()`                       | Built-in CSV parsing (no pandas needed)         |
| `datetime` module              | Timestamped filenames                    | Auto-generate unique file names                 |
| `os.path`, `os.makedirs`       | `save_text_report()`                    | Cross-platform file paths, auto-create folders  |
| Context manager (`with`)       | File reading and writing                 | Auto-closes files even on error                 |
| Exception handling             | `CSVReader.read()`                       | Handles missing files, encoding errors          |
| f-strings                     | Report formatting                        | Clean string interpolation                      |
| tkinter `ttk.Treeview`         | Data preview table                       | Professional tabular data display               |
| tkinter `ttk.Notebook`         | Tabbed interface                         | Organized multi-view UI                         |
| tkinter Canvas + scrollbar     | Scrollable summary section               | Custom scrollable content area                  |

### 6.4 — How Each Feature Works

**File Loading:** User clicks "Load CSV File" → file dialog opens → `CSVReader.read()`
opens the file with UTF-8 encoding, parses headers, and builds a `Dataset` object
containing `Column` objects.

**Type Detection:** Each `Column` runs `_detect_type()` on initialization. It
tries to convert each value to `float()`. If 80% or more succeed, the column is
marked NUMERIC; otherwise TEXT.

**Statistics Calculation:** `Analyzer.analyze_dataset()` loops through every
column and computes stats. For numeric columns, it calculates mean, median
(with proper even/odd handling), standard deviation, min, max, and sum. For
text columns, it counts occurrences and returns the top 5 most frequent values.

**Report Generation:** `ReportGenerator` has two output formats. The text
version uses aligned columns and separator lines for readability. The HTML
version includes embedded CSS with cards, badges, and styled tables.

**UI Updates:** After loading, three tabs are populated simultaneously — the
preview (Treeview with first 100 rows), summary (colored cards), and report
preview (formatted text). Report generation buttons stay disabled until a
file is loaded.

**Timestamped Saves:** Every saved report uses `datetime.now().strftime()`
to create a unique filename, so old reports are never overwritten.

### 6.5 — What Makes This Well-Structured

1. **Separation of Concerns** — UI, business logic, and models are in separate layers
2. **No external dependencies** — uses only Python's standard library (csv, tkinter, datetime, os)
3. **Return tuples** — services return `(success, result)`, no exceptions crossing layers
4. **Auto type detection** — no manual configuration needed for any CSV
5. **Both output formats** — plain text for portability, HTML for presentation
6. **Timestamped reports** — prevents accidental overwrites
7. **Graceful error handling** — every file operation catches specific exceptions
8. **Easy to extend** — adding new statistics means one method in `Analyzer`

---

## How to Run

```bash
cd data_report_generator
python main.py
```

**Requirements:** Python 3.6+ with `tkinter` (included by default on Windows).
No external packages needed — uses only built-in modules: `tkinter`, `csv`,
`datetime`, `os`, `sys`.

**Sample data:** Two ready-to-use CSV files are included in `sample_data/`:
- `sales_data.csv` (50 sales records with 10 columns)
- `student_grades.csv` (30 student records with 10 columns)

**Output location:** All generated reports are saved to the `reports/` folder
with timestamped filenames like `report_20260712_170258.txt` and
`report_20260712_170258.html`.

---

## Screenshot

![Data Report Generator - Data Preview](images/screenshot2.png)
