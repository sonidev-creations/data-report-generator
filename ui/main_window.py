import os
from typing import Optional
import tkinter as tk
from tkinter import filedialog, ttk
import config as cfg
from services.csv_reader import CSVReader
from services.analyzer import Analyzer
from services.report_generator import ReportGenerator
from models.dataset import Dataset


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(cfg.APP_TITLE)
        self.root.geometry(f"{cfg.WINDOW_WIDTH}x{cfg.WINDOW_HEIGHT}")
        self.root.minsize(850, 580)
        self.root.configure(bg=cfg.BG_MAIN)
        self._center_window()

        self.dataset: Optional[Dataset] = None
        self.report_data: Optional[dict] = None

        self._status_base_text = ""
        self._status_color = cfg.TEXT_MUTED
        self._cursor_on = True
        self._header_cursor_on = True

        self._build_ui()
        self._blink_header_cursor()
        self._blink_status_cursor()

    def _center_window(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x = (w - cfg.WINDOW_WIDTH) // 2
        y = (h - cfg.WINDOW_HEIGHT) // 2
        self.root.geometry(f"{cfg.WINDOW_WIDTH}x{cfg.WINDOW_HEIGHT}+{x}+{y}")

    def _build_ui(self):
        self._setup_ttk_theme()
        self._build_top_bar()
        self._build_toolbar()
        self._build_main_content()
        self._build_status_bar()

    def _setup_ttk_theme(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TNotebook", background=cfg.BG_MAIN, borderwidth=0)
        style.configure(
            "TNotebook.Tab", padding=[15, 8], font=cfg.FONT_BODY,
            background=cfg.BG_INPUT, foreground=cfg.TEXT_MUTED, borderwidth=0
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", cfg.PRIMARY)],
            foreground=[("selected", cfg.TEXT_LIGHT)],
        )

        style.configure(
            "Treeview", background=cfg.BG_CARD, fieldbackground=cfg.BG_CARD,
            foreground=cfg.TEXT_DARK, font=cfg.FONT_BODY, rowheight=25, borderwidth=0
        )
        style.configure(
            "Treeview.Heading", font=cfg.FONT_SUBHEADING,
            background=cfg.BG_SIDEBAR, foreground=cfg.PRIMARY,
            borderwidth=1, relief="flat"
        )
        style.map(
            "Treeview",
            background=[("selected", cfg.PRIMARY)],
            foreground=[("selected", cfg.TEXT_LIGHT)],
        )
        style.map("Treeview.Heading", background=[("active", cfg.BG_SIDEBAR)])

        style.configure(
            "TScrollbar", background=cfg.BG_INPUT, troughcolor=cfg.BG_CARD,
            bordercolor=cfg.BORDER, arrowcolor=cfg.PRIMARY,
            darkcolor=cfg.BG_INPUT, lightcolor=cfg.BG_INPUT, relief="flat"
        )
        style.map("TScrollbar", background=[("active", cfg.PRIMARY_DIM)])


    def _build_top_bar(self):
        self.top_canvas = tk.Canvas(self.root, bg=cfg.PRIMARY, height=55, highlightthickness=0)
        self.top_canvas.pack(fill="x")
        self.top_canvas.bind("<Configure>", self._draw_top_bar)

    def _draw_top_bar(self, event=None):
        c = self.top_canvas
        c.delete("all")
        w = c.winfo_width() or cfg.WINDOW_WIDTH
        h = 55

        for y in range(0, h, cfg.SCANLINE_STEP):
            c.create_line(0, y, w, y, fill=cfg.SCANLINE_COLOR, stipple="gray50")

        cursor = "█" if self._header_cursor_on else " "
        c.create_text(
            20, h / 2, anchor="w",
            text=f"> DATA_REPORT_GENERATOR.EXE{cursor}",
            font=cfg.FONT_HEADING, fill=cfg.TEXT_LIGHT
        )
        c.create_text(
            w - 20, h / 2, anchor="e",
            text="[ CSV ANALYTICS TERMINAL ]",
            font=cfg.FONT_SMALL, fill=cfg.TEXT_LIGHT
        )

    def _blink_header_cursor(self):
        self._header_cursor_on = not self._header_cursor_on
        self._draw_top_bar()
        self.root.after(cfg.CURSOR_BLINK_MS, self._blink_header_cursor)

    def _build_toolbar(self):
        bar = tk.Frame(self.root, bg=cfg.BG_CARD, height=60)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        tk.Frame(self.root, bg=cfg.BORDER, height=1).pack(fill="x")

        self.btn_load = self._make_button(
            bar, "[ LOAD CSV FILE ]", cfg.PRIMARY, self._handle_load_csv
        )
        self.btn_load.pack(side="left", padx=(20, 8), pady=12)

        self.btn_txt = self._make_button(
            bar, "[ GENERATE .TXT ]", cfg.INFO, self._handle_generate_txt, disabled=True
        )
        self.btn_txt.pack(side="left", padx=8, pady=12)

        self.btn_html = self._make_button(
            bar, "[ GENERATE .HTML ]", cfg.WARNING, self._handle_generate_html, disabled=True
        )
        self.btn_html.pack(side="left", padx=8, pady=12)

        self.file_label = tk.Label(
            bar, text="> NO FILE LOADED",
            font=cfg.FONT_BODY, bg=cfg.BG_CARD, fg=cfg.TEXT_MUTED
        )
        self.file_label.pack(side="right", padx=20)

    def _make_button(self, parent, text, color, command, disabled=False):
        btn = tk.Button(
            parent, text=text, font=cfg.FONT_BUTTON,
            bg=cfg.BG_INPUT, fg=color,
            activebackground=color, activeforeground=cfg.TEXT_LIGHT,
            disabledforeground=cfg.TEXT_MUTED,
            relief="flat", bd=0, cursor="hand2", padx=18, pady=8,
            highlightthickness=1, highlightbackground=color, highlightcolor=color,
            state="disabled" if disabled else "normal",
            command=command
        )
        return btn

    def _build_main_content(self):
        content = tk.Frame(self.root, bg=cfg.BG_MAIN)
        content.pack(fill="both", expand=True, padx=15, pady=15)

        self.notebook = ttk.Notebook(content)
        self.notebook.pack(fill="both", expand=True)

        self.tab_preview = tk.Frame(self.notebook, bg=cfg.BG_CARD)
        self.notebook.add(self.tab_preview, text="  [ DATA PREVIEW ]  ")
        self._build_preview_tab()

        self.tab_summary = tk.Frame(self.notebook, bg=cfg.BG_CARD)
        self.notebook.add(self.tab_summary, text="  [ SUMMARY STATISTICS ]  ")
        self._build_summary_tab()

        self.tab_report = tk.Frame(self.notebook, bg=cfg.BG_CARD)
        self.notebook.add(self.tab_report, text="  [ REPORT PREVIEW ]  ")
        self._build_report_tab()

    def _build_preview_tab(self):
        container = tk.Frame(self.tab_preview, bg=cfg.BG_CARD)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        self.preview_info = tk.Label(
            container, text="> Load a CSV file to preview the data",
            font=cfg.FONT_BODY, bg=cfg.BG_CARD, fg=cfg.TEXT_MUTED,
            anchor="w"
        )
        self.preview_info.pack(fill="x", pady=(0, 10))

        tree_frame = tk.Frame(
            container, bg=cfg.BG_CARD,
            highlightthickness=1, highlightbackground=cfg.BORDER
        )
        tree_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(tree_frame, show="headings")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

    def _build_summary_tab(self):
        canvas = tk.Canvas(self.tab_summary, bg=cfg.BG_CARD, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.tab_summary, orient="vertical", command=canvas.yview)
        self.summary_container = tk.Frame(canvas, bg=cfg.BG_CARD)

        self.summary_container.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.summary_container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        scrollbar.pack(side="right", fill="y")

        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)

        self.summary_placeholder = self._make_placeholder_screen(
            self.summary_container, "AWAITING CSV INPUT..."
        )

    def _make_placeholder_screen(self, parent, message):
        canvas = tk.Canvas(parent, bg=cfg.BG_CARD, highlightthickness=0, height=260)
        canvas.pack(fill="both", expand=True)
        state = {"on": True}

        def draw(event=None):
            if not canvas.winfo_exists():
                return
            canvas.delete("all")
            w = canvas.winfo_width() or 600
            h = canvas.winfo_height() or 260
            for y in range(0, h, cfg.SCANLINE_STEP):
                canvas.create_line(0, y, w, y, fill=cfg.SCANLINE_COLOR, stipple="gray50")
            cursor = "█" if state["on"] else " "
            canvas.create_text(
                w / 2, h / 2, text=f"{message}{cursor}",
                font=cfg.FONT_MONO, fill=cfg.TEXT_MUTED, justify="center"
            )

        def blink():
            if not canvas.winfo_exists():
                return
            state["on"] = not state["on"]
            draw()
            canvas.after(cfg.CURSOR_BLINK_MS, blink)

        canvas.bind("<Configure>", draw)
        blink()
        return canvas

    def _build_report_tab(self):
        container = tk.Frame(self.tab_report, bg=cfg.BG_CARD)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        text_frame = tk.Frame(
            container, bg=cfg.BG_CARD,
            highlightthickness=1, highlightbackground=cfg.BORDER
        )
        text_frame.pack(fill="both", expand=True)

        self.report_text = tk.Text(
            text_frame, font=cfg.FONT_MONO, bg=cfg.BG_CARD, fg=cfg.TEXT_DARK,
            insertbackground=cfg.PRIMARY,
            selectbackground=cfg.PRIMARY, selectforeground=cfg.TEXT_LIGHT,
            relief="flat", bd=0, wrap="none", padx=15, pady=15
        )
        vsb = ttk.Scrollbar(text_frame, orient="vertical", command=self.report_text.yview)
        hsb = ttk.Scrollbar(text_frame, orient="horizontal", command=self.report_text.xview)
        self.report_text.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.report_text.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        text_frame.grid_rowconfigure(0, weight=1)
        text_frame.grid_columnconfigure(0, weight=1)

        self.report_text.insert(
            "1.0",
            "\n\n\n     > AWAITING CSV INPUT...\n"
            "     > Load a CSV file to generate the report preview.\n"
        )
        self.report_text.config(state="disabled")

    def _build_status_bar(self):
        tk.Frame(self.root, bg=cfg.BORDER, height=1).pack(fill="x")

        bar = tk.Frame(self.root, bg=cfg.BG_SIDEBAR, height=28)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        self.status = tk.Label(
            bar, text="", font=cfg.FONT_SMALL, bg=cfg.BG_SIDEBAR, fg=cfg.TEXT_MUTED,
            anchor="w", padx=15
        )
        self.status.pack(side="left", fill="both", expand=True)

        self._set_status("System ready. Load a CSV file to begin.", cfg.TEXT_MUTED)

    def _blink_status_cursor(self):
        self._cursor_on = not self._cursor_on
        self._render_status()
        self.root.after(cfg.CURSOR_BLINK_MS, self._blink_status_cursor)

    def _render_status(self):
        cursor = "█" if self._cursor_on else " "
        self.status.config(text=f"> {self._status_base_text} {cursor}", fg=self._status_color)

    def _handle_load_csv(self):
        filepath = filedialog.askopenfilename(
            title="Select a CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )

        if not filepath:
            return

        self._set_status(f"Loading {os.path.basename(filepath)}...", cfg.INFO)

        success, result = CSVReader.read(filepath)

        if not success:
            self._set_status(f"ERROR: {result}", cfg.ERROR)
            return

        self.dataset = result
        self.report_data = Analyzer.analyze_dataset(self.dataset)

        self._update_preview()
        self._update_summary()
        self._update_report_preview()

        self.btn_txt.config(state="normal")
        self.btn_html.config(state="normal")

        self.file_label.config(
            text=f"[ {self.dataset.get_filename()} ]  "
                 f"({self.dataset.get_row_count()} ROWS, {self.dataset.get_column_count()} COLS)",
            fg=cfg.PRIMARY
        )
        self._set_status(
            f"Loaded {self.dataset.get_filename()} successfully. "
            f"{self.dataset.get_row_count()} rows analyzed.",
            cfg.SUCCESS
        )

    def _handle_generate_txt(self):
        if not self.report_data:
            return

        filepath = ReportGenerator.save_text_report(self.report_data, cfg.REPORTS_FOLDER)
        self._set_status(f"TXT report saved: {filepath}", cfg.SUCCESS)

    def _handle_generate_html(self):
        if not self.report_data:
            return

        filepath = ReportGenerator.save_html_report(self.report_data, cfg.REPORTS_FOLDER)
        self._set_status(f"HTML report saved: {filepath}", cfg.SUCCESS)

    def _update_preview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        headers = self.dataset.headers
        self.tree["columns"] = headers

        for header in headers:
            self.tree.heading(header, text=header)
            self.tree.column(header, width=120, minwidth=80, anchor="w")

        display_rows = self.dataset.rows[:100]
        for row in display_rows:
            padded = list(row) + [""] * (len(headers) - len(row))
            self.tree.insert("", "end", values=padded[:len(headers)])

        total = self.dataset.get_row_count()
        showing = min(100, total)
        self.preview_info.config(
            text=f"> Showing {showing} of {total:,} rows  |  {self.dataset.get_column_count()} columns",
            fg=cfg.TEXT_DARK
        )

    def _update_summary(self):
        for widget in self.summary_container.winfo_children():
            widget.destroy()

        rd = self.report_data

        overview_frame = tk.Frame(self.summary_container, bg=cfg.BG_CARD)
        overview_frame.pack(fill="x", pady=(0, 20))

        tk.Label(
            overview_frame, text="[ OVERVIEW ]", font=cfg.FONT_TITLE,
            bg=cfg.BG_CARD, fg=cfg.PRIMARY
        ).pack(anchor="w", pady=(0, 10))

        cards_frame = tk.Frame(overview_frame, bg=cfg.BG_CARD)
        cards_frame.pack(fill="x")

        cards = [
            ("Total Rows", f"{rd['total_rows']:,}", cfg.PRIMARY),
            ("Total Columns", str(rd['total_columns']), cfg.INFO),
            ("Numeric Columns", str(rd['numeric_columns']), cfg.WARNING),
            ("Text Columns", str(rd['text_columns']), "#B833FF"),
        ]

        for i, (label, value, color) in enumerate(cards):
            card = tk.Frame(
                cards_frame, bg=cfg.BG_INPUT,
                highlightthickness=1, highlightbackground=cfg.BORDER
            )
            card.grid(row=0, column=i, padx=5, sticky="ew", ipady=15, ipadx=15)
            cards_frame.grid_columnconfigure(i, weight=1)

            tk.Frame(card, bg=color, height=4).pack(fill="x")

            tk.Label(
                card, text=label.upper(), font=cfg.FONT_SMALL,
                bg=cfg.BG_INPUT, fg=cfg.TEXT_MUTED
            ).pack(anchor="w", padx=15, pady=(10, 2))

            tk.Label(
                card, text=value, font=(cfg.FONT_FAMILY, 24, "bold"),
                bg=cfg.BG_INPUT, fg=color
            ).pack(anchor="w", padx=15)

        tk.Label(
            self.summary_container, text="[ COLUMN DETAILS ]", font=cfg.FONT_TITLE,
            bg=cfg.BG_CARD, fg=cfg.PRIMARY
        ).pack(anchor="w", pady=(10, 10))

        for col_stats in rd["columns"]:
            self._add_column_card(col_stats)

    def _add_column_card(self, stats):
        card = tk.Frame(
            self.summary_container, bg=cfg.BG_INPUT,
            highlightthickness=1, highlightbackground=cfg.BORDER
        )
        card.pack(fill="x", pady=6, ipadx=15, ipady=12)

        header = tk.Frame(card, bg=cfg.BG_INPUT)
        header.pack(fill="x", anchor="w")

        tk.Label(
            header, text=stats["name"], font=cfg.FONT_HEADING,
            bg=cfg.BG_INPUT, fg=cfg.PRIMARY
        ).pack(side="left")

        type_colors = {
            "numeric": ("#00251A", cfg.INFO),
            "text": ("#242000", cfg.WARNING),
            "date": ("#1A0026", "#C77DFF"),
        }
        bg_c, fg_c = type_colors.get(stats["type"], (cfg.BG_CARD, cfg.TEXT_DARK))

        tk.Label(
            header, text=f"  {stats['type'].upper()}  ",
            font=cfg.FONT_SMALL, bg=bg_c, fg=fg_c, padx=8, pady=2
        ).pack(side="left", padx=10)

        grid = tk.Frame(card, bg=cfg.BG_INPUT)
        grid.pack(fill="x", pady=(8, 0))

        basic_stats = [
            ("Total", stats["total_count"]),
            ("Non-Empty", stats["non_empty_count"]),
            ("Missing", stats["missing_count"]),
            ("Unique", stats["unique_count"]),
        ]

        for i, (label, value) in enumerate(basic_stats):
            self._add_stat_item(grid, label, value, 0, i)

        if stats["type"] == "numeric" and "min" in stats:
            numeric_stats = [
                ("Min", f"{stats['min']:.2f}"),
                ("Max", f"{stats['max']:.2f}"),
                ("Mean", f"{stats['mean']:.2f}"),
                ("Median", f"{stats['median']:.2f}"),
            ]
            for i, (label, value) in enumerate(numeric_stats):
                self._add_stat_item(grid, label, value, 1, i)

            extra_stats = [
                ("Sum", f"{stats['sum']:.2f}"),
                ("Std Dev", f"{stats['std_dev']:.2f}"),
                ("Range", f"{stats['range']:.2f}"),
            ]
            for i, (label, value) in enumerate(extra_stats):
                self._add_stat_item(grid, label, value, 2, i)

        elif stats["type"] == "text" and stats.get("most_common"):
            top_frame = tk.Frame(card, bg=cfg.BG_INPUT)
            top_frame.pack(fill="x", pady=(10, 0))
            tk.Label(
                top_frame, text="Top values:", font=cfg.FONT_SMALL,
                bg=cfg.BG_INPUT, fg=cfg.TEXT_MUTED
            ).pack(anchor="w")

            for value, count in stats["most_common"][:3]:
                tk.Label(
                    top_frame, text=f"  • {value}  ({count})",
                    font=cfg.FONT_BODY, bg=cfg.BG_INPUT, fg=cfg.TEXT_DARK
                ).pack(anchor="w")

        for i in range(4):
            grid.grid_columnconfigure(i, weight=1)

    def _add_stat_item(self, parent, label, value, row, col):
        item = tk.Frame(parent, bg=cfg.BG_INPUT)
        item.grid(row=row, column=col, sticky="w", padx=(0, 20), pady=2)

        tk.Label(
            item, text=f"{label}:", font=cfg.FONT_SMALL,
            bg=cfg.BG_INPUT, fg=cfg.TEXT_MUTED
        ).pack(side="left")

        tk.Label(
            item, text=str(value), font=cfg.FONT_SUBHEADING,
            bg=cfg.BG_INPUT, fg=cfg.TEXT_DARK
        ).pack(side="left", padx=(5, 0))

    def _update_report_preview(self):
        content = ReportGenerator.generate_text_report(self.report_data)
        self.report_text.config(state="normal")
        self.report_text.delete("1.0", "end")
        self.report_text.insert("1.0", content)
        self.report_text.config(state="disabled")

    def _set_status(self, text, color=None):
        self._status_base_text = text
        self._status_color = color or cfg.TEXT_MUTED
        self._render_status()

    def run(self):
        self.root.mainloop()
