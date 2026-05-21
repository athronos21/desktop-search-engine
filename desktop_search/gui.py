"""
Desktop Search Engine — Clean UI with Sort Controls
"""

import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from engine import SearchEngine

# ── Palette ────────────────────────────────────────────────────────────
BG        = "#1a1a2e"
SIDEBAR   = "#16213e"
PANEL     = "#0f3460"
SURFACE   = "#1e2a3a"
INPUT_BG  = "#0d1b2a"
BORDER    = "#2d4a6e"
ACCENT    = "#4fc3f7"
ACCENT2   = "#29b6f6"
BTN_RED   = "#c62828"
BTN_RED_H = "#e53935"
TEXT      = "#e8eaf6"
TEXT_DIM  = "#90a4ae"
TEXT_HINT = "#546e7a"
ROW_A     = "#1e2a3a"
ROW_B     = "#162030"
SEL_BG    = "#0d47a1"
SEL_FG    = "#e3f2fd"
WHITE     = "#ffffff"

F_NORMAL = ("DejaVu Sans", 10)
F_SMALL  = ("DejaVu Sans", 9)
F_BOLD   = ("DejaVu Sans", 10, "bold")
F_TITLE  = ("DejaVu Sans", 11, "bold")
F_MONO   = ("DejaVu Sans Mono", 10)
F_TAG    = ("DejaVu Sans", 8, "bold")


class SearchApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Desktop Search Engine")
        self.geometry("1200x720")
        self.minsize(900, 560)
        self.configure(bg=BG)

        self._engine       = SearchEngine()
        self._results      = []
        self._sort_reverse = True   # True = descending

        self._setup_ttk()
        self._layout()
        self._refresh_stats()

    # ------------------------------------------------------------------
    # TTK theme
    # ------------------------------------------------------------------
    def _setup_ttk(self):
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure("TScrollbar",
            background=BORDER, troughcolor=BG,
            arrowcolor=TEXT_DIM, borderwidth=0,
            relief="flat", width=10)

        s.configure("R.Treeview",
            background=ROW_A, foreground=TEXT,
            fieldbackground=ROW_A,
            rowheight=30, borderwidth=0,
            font=F_NORMAL)
        s.configure("R.Treeview.Heading",
            background=PANEL, foreground=TEXT_DIM,
            font=F_TAG, relief="flat", borderwidth=0)
        s.map("R.Treeview",
            background=[("selected", SEL_BG)],
            foreground=[("selected", SEL_FG)])

        self.option_add("*TCombobox*Listbox.background",       SURFACE)
        self.option_add("*TCombobox*Listbox.foreground",       TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", SEL_BG)
        self.option_add("*TCombobox*Listbox.selectForeground", SEL_FG)

    # ------------------------------------------------------------------
    # Root layout
    # ------------------------------------------------------------------
    def _layout(self):
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._make_sidebar()
        self._make_main()

    # ------------------------------------------------------------------
    # SIDEBAR
    # ------------------------------------------------------------------
    def _make_sidebar(self):
        sb = tk.Frame(self, bg=SIDEBAR, width=240)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.pack_propagate(False)

        # Title
        tk.Frame(sb, bg=SIDEBAR, height=6).pack(fill=tk.X)
        hdr = tk.Frame(sb, bg=SIDEBAR)
        hdr.pack(fill=tk.X, padx=14, pady=4)
        tk.Label(hdr, text="🔍", bg=SIDEBAR, fg=ACCENT,
                 font=("DejaVu Sans", 14)).pack(side=tk.LEFT)
        tk.Label(hdr, text=" SearchDesk", bg=SIDEBAR, fg=TEXT,
                 font=F_TITLE).pack(side=tk.LEFT)

        self._hr(sb)

        # Search mode
        mf = tk.Frame(sb, bg=SIDEBAR)
        mf.pack(fill=tk.X, padx=14, pady=10)
        tk.Label(mf, text="SEARCH MODE", bg=SIDEBAR,
                 fg=TEXT_HINT, font=F_TAG).pack(anchor=tk.W, pady=(0, 6))
        self._mode_var = tk.StringVar(value="AND")
        for val, desc in [("AND", "All terms must match"),
                          ("OR",  "Any term matches")]:
            r = tk.Frame(mf, bg=SIDEBAR)
            r.pack(fill=tk.X, pady=2)
            tk.Radiobutton(r, text=val, variable=self._mode_var, value=val,
                           bg=SIDEBAR, fg=TEXT, selectcolor=PANEL,
                           activebackground=SIDEBAR, activeforeground=ACCENT,
                           font=F_BOLD, bd=0,
                           highlightthickness=0).pack(side=tk.LEFT)
            tk.Label(r, text=desc, bg=SIDEBAR, fg=TEXT_DIM,
                     font=F_SMALL).pack(side=tk.LEFT, padx=(6, 0))

        self._hr(sb)

        # Add to index
        af = tk.Frame(sb, bg=SIDEBAR)
        af.pack(fill=tk.X, padx=14, pady=10)
        tk.Label(af, text="ADD TO INDEX", bg=SIDEBAR,
                 fg=TEXT_HINT, font=F_TAG).pack(anchor=tk.W, pady=(0, 8))

        self._sb_btn(af, "  📂  Add Folder…",
                     self._add_folder,
                     bg=ACCENT2, fg="#000000",
                     hover="#0288d1").pack(fill=tk.X, pady=(0, 6))

        self._sb_btn(af, "  📄  Add File(s)…",
                     self._add_files,
                     bg=SURFACE, fg=TEXT,
                     hover=BORDER).pack(fill=tk.X)

        self._hr(sb)

        # Stats
        stf = tk.Frame(sb, bg=SIDEBAR)
        stf.pack(fill=tk.X, padx=14, pady=10)
        tk.Label(stf, text="INDEX STATS", bg=SIDEBAR,
                 fg=TEXT_HINT, font=F_TAG).pack(anchor=tk.W, pady=(0, 6))
        self._stat_docs  = self._stat_row(stf, "Documents")
        self._stat_terms = self._stat_row(stf, "Unique Terms")

        self._hr(sb)

        clf = tk.Frame(sb, bg=SIDEBAR)
        clf.pack(fill=tk.X, padx=14, pady=10)
        self._sb_btn(clf, "🗑  Clear Entire Index",
                     self._clear_index,
                     bg=BTN_RED, fg=WHITE,
                     hover=BTN_RED_H).pack(fill=tk.X)

        self._hr(sb)

        # Progress
        pf = tk.Frame(sb, bg=SIDEBAR)
        pf.pack(fill=tk.X, padx=14, pady=8, side=tk.BOTTOM)
        self._progress_var = tk.StringVar(value="Ready")
        tk.Label(pf, textvariable=self._progress_var,
                 bg=SIDEBAR, fg=TEXT_DIM,
                 font=F_SMALL, wraplength=210,
                 justify=tk.LEFT).pack(anchor=tk.W)

    def _hr(self, parent):
        tk.Frame(parent, bg=BORDER, height=1).pack(fill=tk.X)

    def _sb_btn(self, parent, text, cmd, bg, fg=TEXT,
                hover=None, font=None, px=12, py=7):
        hover = hover or bg
        font  = font  or F_BOLD
        b = tk.Button(parent, text=text, command=cmd,
                      bg=bg, fg=fg,
                      activebackground=hover, activeforeground=fg,
                      font=font, relief=tk.FLAT, bd=0,
                      padx=px, pady=py, cursor="hand2")
        b.bind("<Enter>", lambda _: b.config(bg=hover))
        b.bind("<Leave>", lambda _: b.config(bg=bg))
        return b

    def _stat_row(self, parent, label):
        row = tk.Frame(parent, bg=SIDEBAR)
        row.pack(fill=tk.X, pady=2)
        tk.Label(row, text=label, bg=SIDEBAR,
                 fg=TEXT_DIM, font=F_SMALL).pack(side=tk.LEFT)
        lbl = tk.Label(row, text="0", bg=SIDEBAR,
                       fg=ACCENT, font=F_BOLD)
        lbl.pack(side=tk.RIGHT)
        return lbl

    # ------------------------------------------------------------------
    # MAIN PANEL
    # ------------------------------------------------------------------
    def _make_main(self):
        main = tk.Frame(self, bg=BG)
        main.grid(row=0, column=1, sticky="nsew")
        main.rowconfigure(1, weight=1)
        main.columnconfigure(0, weight=1)

        self._make_searchbar(main)
        self._make_results(main)
        self._make_preview(main)
        self._make_statusbar(main)

    # ── Search bar ─────────────────────────────────────────────────────
    def _make_searchbar(self, parent):
        wrap = tk.Frame(parent, bg=BG, padx=16, pady=12)
        wrap.grid(row=0, column=0, sticky="ew")

        border_f = tk.Frame(wrap, bg=BORDER, padx=1, pady=1)
        border_f.pack(fill=tk.X)
        inner = tk.Frame(border_f, bg=INPUT_BG)
        inner.pack(fill=tk.X)

        tk.Label(inner, text="🔍", bg=INPUT_BG, fg=TEXT_DIM,
                 font=("DejaVu Sans", 11)).pack(side=tk.LEFT, padx=(12, 4))

        self._query_var = tk.StringVar()
        self._entry = tk.Entry(inner,
            textvariable=self._query_var,
            bg=INPUT_BG, fg=TEXT,
            insertbackground=ACCENT,
            relief=tk.FLAT, bd=0,
            font=("DejaVu Sans", 12),
            highlightthickness=0)
        self._entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=10)
        self._entry.bind("<Return>",   lambda _: self._do_search())
        self._entry.bind("<FocusIn>",  lambda _: border_f.config(bg=ACCENT))
        self._entry.bind("<FocusOut>", lambda _: border_f.config(bg=BORDER))
        self._entry.focus_set()

        tk.Label(inner, text="Enter ↵", bg=INPUT_BG,
                 fg=TEXT_HINT, font=F_SMALL).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(inner, text="Search", command=self._do_search,
                  bg=ACCENT2, fg="#000000",
                  activebackground="#0288d1", activeforeground="#000000",
                  font=F_BOLD, relief=tk.FLAT, bd=0,
                  padx=20, pady=10, cursor="hand2").pack(
                      side=tk.LEFT, padx=(0, 1))

    # ── Results table with sort toolbar ────────────────────────────────
    def _make_results(self, parent):
        wrap = tk.Frame(parent, bg=BG, padx=16)
        wrap.grid(row=1, column=0, sticky="nsew")
        wrap.rowconfigure(1, weight=1)
        wrap.columnconfigure(0, weight=1)

        # ── Sort toolbar ──────────────────────────────────────────
        toolbar = tk.Frame(wrap, bg=BG)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(6, 4))

        # Left: result count
        self._count_var = tk.StringVar(value="")
        tk.Label(toolbar, textvariable=self._count_var,
                 bg=BG, fg=TEXT_DIM,
                 font=F_SMALL).pack(side=tk.LEFT)

        # Right: sort controls
        sort_frame = tk.Frame(toolbar, bg=PANEL,
                              highlightthickness=1,
                              highlightbackground=BORDER)
        sort_frame.pack(side=tk.RIGHT)

        tk.Label(sort_frame, text=" Sort:", bg=PANEL,
                 fg=TEXT_DIM, font=F_TAG).pack(side=tk.LEFT, padx=(6, 2))

        self._sort_col = tk.StringVar(value="Score")
        for col in ("Score", "Name", "Path"):
            rb = tk.Radiobutton(sort_frame, text=col,
                                variable=self._sort_col, value=col,
                                command=self._apply_sort,
                                bg=PANEL, fg=TEXT_DIM,
                                selectcolor=SURFACE,
                                activebackground=PANEL,
                                activeforeground=ACCENT,
                                font=F_SMALL, bd=0,
                                highlightthickness=0)
            rb.pack(side=tk.LEFT, padx=4, pady=4)

        # Asc / Desc toggle button
        self._sort_order_var = tk.StringVar(value="↓ Desc")
        self._sort_btn = tk.Button(sort_frame,
                  textvariable=self._sort_order_var,
                  command=self._toggle_sort_order,
                  bg=SURFACE, fg=TEXT_DIM,
                  activebackground=BORDER, activeforeground=TEXT,
                  font=F_SMALL, relief=tk.FLAT, bd=0,
                  padx=8, pady=4, cursor="hand2")
        self._sort_btn.pack(side=tk.LEFT, padx=(2, 6))

        # ── Table ─────────────────────────────────────────────────
        tf = tk.Frame(wrap, bg=BG)
        tf.grid(row=1, column=0, sticky="nsew")

        cols = ("rank", "name", "score", "path")
        self._tree = ttk.Treeview(tf, columns=cols,
                                  show="headings",
                                  style="R.Treeview",
                                  selectmode="browse")

        # Clickable headers also trigger sort
        for col, label, anc in [
            ("rank",  "#",          "center"),
            ("name",  "File Name",  "w"),
            ("score", "Score ↓",    "center"),
            ("path",  "Full Path",  "w"),
        ]:
            self._tree.heading(col, text=label, anchor=anc,
                               command=lambda c=col: self._sort_by_heading(c))

        self._tree.column("rank",  width=44,  minwidth=44,  stretch=False, anchor="center")
        self._tree.column("name",  width=230, minwidth=150, stretch=False, anchor="w")
        self._tree.column("score", width=80,  minwidth=60,  stretch=False, anchor="center")
        self._tree.column("path",  minwidth=200,             stretch=True,  anchor="w")

        vsb = ttk.Scrollbar(tf, orient=tk.VERTICAL,
                            command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)
        self._tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.LEFT, fill=tk.Y)

        self._tree.bind("<<TreeviewSelect>>", self._on_select)
        self._tree.bind("<Double-1>",         self._open_file)

        self._tree.tag_configure("even", background=ROW_A)
        self._tree.tag_configure("odd",  background=ROW_B)

    # ── Preview ────────────────────────────────────────────────────────
    def _make_preview(self, parent):
        wrap = tk.Frame(parent, bg=BG, padx=16, pady=6)
        wrap.grid(row=2, column=0, sticky="ew")

        card = tk.Frame(wrap, bg=SURFACE,
                        highlightthickness=1,
                        highlightbackground=BORDER)
        card.pack(fill=tk.X)

        hdr = tk.Frame(card, bg=PANEL, padx=12, pady=6)
        hdr.pack(fill=tk.X)
        tk.Label(hdr, text="PREVIEW", bg=PANEL,
                 fg=TEXT_DIM, font=F_TAG).pack(side=tk.LEFT)
        self._preview_name = tk.StringVar(value="")
        tk.Label(hdr, textvariable=self._preview_name,
                 bg=PANEL, fg=ACCENT,
                 font=F_SMALL).pack(side=tk.LEFT, padx=(10, 0))
        tk.Label(hdr, text="Double-click a result to open",
                 bg=PANEL, fg=TEXT_HINT,
                 font=F_SMALL).pack(side=tk.RIGHT)

        self._preview = tk.Text(card,
            height=6, bg=SURFACE, fg=TEXT,
            font=F_MONO, relief=tk.FLAT, wrap=tk.WORD,
            state=tk.DISABLED, bd=0, highlightthickness=0,
            padx=14, pady=10, spacing1=3, spacing3=3,
            selectbackground=SEL_BG, selectforeground=SEL_FG)
        self._preview.pack(fill=tk.X)

    # ── Status bar ─────────────────────────────────────────────────────
    def _make_statusbar(self, parent):
        bar = tk.Frame(parent, bg=PANEL,
                       highlightthickness=1,
                       highlightbackground=BORDER)
        bar.grid(row=3, column=0, sticky="ew")

        self._status_var = tk.StringVar(value="Ready")
        tk.Label(bar, textvariable=self._status_var,
                 bg=PANEL, fg=TEXT_DIM,
                 font=F_SMALL, anchor=tk.W,
                 padx=14, pady=5).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(bar, text="SearchDesk v1.0",
                 bg=PANEL, fg=TEXT_HINT,
                 font=F_SMALL, padx=14).pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    # Sort logic
    # ------------------------------------------------------------------
    def _sort_by_heading(self, col):
        """Column header click — map column to sort key and toggle."""
        mapping = {"rank": "Score", "score": "Score",
                   "name": "Name",  "path":  "Path"}
        self._sort_col.set(mapping.get(col, "Score"))
        self._sort_reverse = not self._sort_reverse
        self._sort_order_var.set("↓ Desc" if self._sort_reverse else "↑ Asc")
        self._apply_sort()

    def _toggle_sort_order(self):
        self._sort_reverse = not self._sort_reverse
        self._sort_order_var.set("↓ Desc" if self._sort_reverse else "↑ Asc")
        self._apply_sort()

    def _apply_sort(self):
        if not self._results:
            return
        col = self._sort_col.get()
        rev = self._sort_reverse

        if col == "Score":
            self._results.sort(key=lambda r: r["score"], reverse=rev)
        elif col == "Name":
            self._results.sort(key=lambda r: r["title"].lower(), reverse=rev)
        elif col == "Path":
            self._results.sort(key=lambda r: r["path"].lower(), reverse=rev)

        # Update heading arrows
        arrow = " ↓" if rev else " ↑"
        labels = {"rank": "#", "name": "File Name",
                  "score": "Score", "path": "Full Path"}
        active = {"Score": "score", "Name": "name", "Path": "path"}[col]
        for c, lbl in labels.items():
            self._tree.heading(c, text=lbl + (arrow if c == active else ""))

        self._redraw_tree()

    def _redraw_tree(self):
        for row in self._tree.get_children():
            self._tree.delete(row)
        for i, r in enumerate(self._results):
            tag = "even" if i % 2 == 0 else "odd"
            self._tree.insert("", tk.END, tags=(tag,),
                              values=(i + 1,
                                      r["title"],
                                      f"{r['score']:.4f}",
                                      r["path"]))

    # ------------------------------------------------------------------
    # Index management
    # ------------------------------------------------------------------
    def _add_folder(self):
        folder = filedialog.askdirectory(parent=self, title="Select Folder to Index")
        if not folder:
            return
        name = os.path.basename(folder) or folder
        self._progress_var.set("Indexing…")
        self._status_var.set(f"Indexing '{name}' …")
        self.update_idletasks()

        def _prog(fp):
            n = os.path.basename(fp)
            self.after(0, lambda v=n:
                       self._progress_var.set(f"Indexing…\n{v}"))

        def _done(count, terms):
            self.after(0, lambda:
                self._progress_var.set(f"Done — {count} files"))
            self.after(0, self._refresh_stats)
            self.after(0, lambda:
                self._status_var.set(
                    f"Indexed {count} file{'s' if count!=1 else ''} "
                    f"from '{name}'  ·  {terms} unique terms"))

        self._engine.index_directory(folder,
                                     progress_cb=_prog,
                                     done_cb=_done)

    def _add_files(self):
        paths = filedialog.askopenfilenames(
            parent=self,
            title="Select File(s) to Index",
            filetypes=[
                ("All supported files",
                 " ".join([
                     "*.txt","*.md","*.rst","*.csv","*.log",
                     "*.py","*.js","*.ts","*.html","*.htm",
                     "*.css","*.json","*.yaml","*.yml",
                     "*.xml","*.toml","*.ini","*.cfg",
                 ])),
                ("Text files",       "*.txt"),
                ("Markdown",         "*.md"),
                ("Python files",     "*.py"),
                ("HTML files",       "*.html"),
                ("JSON files",       "*.json"),
                ("YAML files",       "*.yaml *.yml"),
                ("All files",        "*"),
            ])
        if not paths:
            return

        added   = 0
        skipped = 0
        failed  = []

        for p in paths:
            try:
                if self._engine.index_file(p):
                    added += 1
                else:
                    skipped += 1
            except Exception as e:
                failed.append(os.path.basename(p))

        self._refresh_stats()

        msg = f"Added {added} file{'s' if added!=1 else ''}"
        if skipped:
            msg += f"  ·  {skipped} already indexed"
        if failed:
            msg += f"  ·  {len(failed)} failed: {', '.join(failed[:3])}"

        self._status_var.set(msg)
        self._progress_var.set(
            f"Added {added} file{'s' if added!=1 else ''}"
            + (f"\n{skipped} skipped" if skipped else ""))

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------
    def _do_search(self):
        query = self._query_var.get().strip()
        if not query:
            return
        mode = self._mode_var.get()
        self._results = self._engine.search(query, mode=mode)

        # Apply current sort before drawing
        self._apply_sort() if self._results else self._redraw_tree()

        n = len(self._results)
        self._count_var.set(
            f"{n} result{'s' if n!=1 else ''} for \"{query}\"  [{mode}]")
        self._set_preview("", "")
        self._status_var.set(
            f'Query: "{query}"  ·  Mode: {mode}  ·  '
            f'{n} match{"es" if n!=1 else ""} found')

    def _on_select(self, _e):
        sel = self._tree.selection()
        if not sel:
            return
        idx = self._tree.index(sel[0])
        if idx < len(self._results):
            r = self._results[idx]
            self._set_preview(
                r.get("snippet", "(no preview available)"),
                r["title"])

    def _open_file(self, _e):
        sel = self._tree.selection()
        if not sel:
            return
        idx = self._tree.index(sel[0])
        if idx < len(self._results):
            path = self._results[idx]["path"]
            try:
                if sys.platform == "win32":
                    os.startfile(path)              # type: ignore
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", path])
                else:
                    subprocess.Popen(["xdg-open", path])
            except Exception as e:
                messagebox.showerror("Error", f"Cannot open file:\n{e}")

    def _clear_index(self):
        if not messagebox.askyesno("Clear Index",
                                   "Delete ALL indexed data?\nThis cannot be undone.",
                                   icon="warning"):
            return
        self._engine.clear_index()
        for row in self._tree.get_children():
            self._tree.delete(row)
        self._results = []
        self._count_var.set("")
        self._set_preview("", "")
        self._progress_var.set("Index cleared")
        self._refresh_stats()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _set_preview(self, text, name):
        self._preview_name.set(name)
        self._preview.configure(state=tk.NORMAL)
        self._preview.delete("1.0", tk.END)
        self._preview.insert(tk.END, text)
        self._preview.configure(state=tk.DISABLED)

    def _refresh_stats(self):
        st = self._engine.stats()
        self._stat_docs.config( text=str(st["documents"]))
        self._stat_terms.config(text=str(st["terms"]))
        self._status_var.set(
            f"Index: {st['documents']} docs  ·  "
            f"{st['terms']} terms  ·  {st['index_path']}")


def main():
    app = SearchApp()
    app.mainloop()


if __name__ == "__main__":
    main()
