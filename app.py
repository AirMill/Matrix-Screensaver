import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox

from render import Renderer


PRESET_FIELDS = [
    "slot",
    "density",
    "layer_count",
    "layer_font_shrink_pct",
    "layer_speed_drop_pct",
    "layer_density_drop_pct",
    "speed_min",
    "speed_max",
    "length_min",
    "length_max",
    "long_stream_probability",
    "long_length_min",
    "long_length_max",
    "font_min",
    "font_max",
    "jitter_min",
    "jitter_max",
    "mutation_min",
    "mutation_max",
    "head_mutation_min",
    "head_mutation_max",
    "gap_min",
    "gap_max",
    "copy_head_probability",
    "typewriter_probability",
    "symbol_change_min",
    "symbol_change_max",
    "fade_life_min",
    "fade_life_max",
    "short_tail_end_brightness",
    "long_tail_end_brightness",
    "long_fade_threshold",
    "trail_alpha",
    "max_visible_tail",
    "frame_delay_ms",
    "fourth_symbol_change_min",
    "fourth_symbol_change_max",
    "stream_kind_1_pct",
    "stream_kind_2_pct",
    "stream_kind_3_pct",
    "stream_kind_4_pct",
]


class MatrixStyle:
    BG = "#050805"
    PANEL = "#081008"
    PANEL_2 = "#0b140b"
    BORDER = "#163116"
    TEXT = "#b7ffb7"
    TEXT_DIM = "#7ccf7c"
    ACCENT = "#38ff6f"
    ACCENT_2 = "#1e8f43"


class ScrollableControls(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self.canvas = tk.Canvas(
            self,
            highlightthickness=0,
            bg=MatrixStyle.PANEL,
            bd=0,
        )
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas, style="Matrix.TFrame")

        self.inner.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.inner,
            anchor="nw"
        )

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width)
        )

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


class CompactSection(ttk.LabelFrame):
    def __init__(self, parent, text):
        super().__init__(parent, text=text, padding=6, style="Matrix.TLabelframe")
        self.pack(fill="x", pady=4, padx=0)


class App:
    def __init__(self, root):
        self.root = root
        self.fullscreen = False
        self.controls_visible = True
        self.control_outer = None
        self.preview = None
        self.preview_container = None

        self._configure_styles()

        root.title("Matrix Stream Tuner")
        root.geometry("1480x920")
        root.minsize(1080, 700)
        root.configure(bg=MatrixStyle.BG)

        root.columnconfigure(0, weight=0)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        self.control_outer = ttk.Frame(root, padding=8, style="Matrix.TFrame")
        self.control_outer.grid(row=0, column=0, sticky="nsew")

        self.preview_container = ttk.Frame(root, style="Matrix.TFrame")
        self.preview_container.grid(row=0, column=1, sticky="nsew")

        self.preview_container.rowconfigure(0, weight=1)
        self.preview_container.columnconfigure(0, weight=1)

        self.controls = ScrollableControls(self.control_outer)
        self.controls.pack(fill="both", expand=True)

        self.preview = ttk.Frame(self.preview_container, style="Matrix.TFrame")
        self.preview.grid(row=0, column=0, sticky="nsew")
        self.preview.rowconfigure(0, weight=1)
        self.preview.columnconfigure(0, weight=1)

        self.renderer = Renderer(self.preview)
        self.build_controls(self.controls.inner)

        root.bind("<Escape>", self.on_escape)
        root.bind("<F11>", lambda _e: self.toggle_fullscreen())
        root.bind("<Control-s>", lambda _e: self.save_preset())
        root.bind("<Control-o>", lambda _e: self.load_preset())

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        self.root.option_add("*Font", "{Segoe UI} 9")

        style.configure(
            "Matrix.TFrame",
            background=MatrixStyle.PANEL,
        )
        style.configure(
            "Matrix.TLabel",
            background=MatrixStyle.PANEL,
            foreground=MatrixStyle.TEXT,
            padding=0,
        )
        style.configure(
            "MatrixHeader.TLabel",
            background=MatrixStyle.PANEL,
            foreground=MatrixStyle.ACCENT,
            font=("Segoe UI", 13, "bold"),
            padding=0,
        )
        style.configure(
            "MatrixSub.TLabel",
            background=MatrixStyle.PANEL,
            foreground=MatrixStyle.TEXT_DIM,
            padding=0,
        )
        style.configure(
            "Matrix.TButton",
            background=MatrixStyle.PANEL_2,
            foreground=MatrixStyle.TEXT,
            bordercolor=MatrixStyle.BORDER,
            lightcolor=MatrixStyle.BORDER,
            darkcolor=MatrixStyle.BORDER,
            focusthickness=1,
            focuscolor=MatrixStyle.ACCENT,
            padding=(8, 4),
        )
        style.map(
            "Matrix.TButton",
            background=[("active", MatrixStyle.ACCENT_2)],
            foreground=[("active", "#f2fff2")],
        )
        style.configure(
            "Matrix.TLabelframe",
            background=MatrixStyle.PANEL_2,
            foreground=MatrixStyle.ACCENT,
            bordercolor=MatrixStyle.BORDER,
            lightcolor=MatrixStyle.BORDER,
            darkcolor=MatrixStyle.BORDER,
            relief="solid",
        )
        style.configure(
            "Matrix.TLabelframe.Label",
            background=MatrixStyle.PANEL_2,
            foreground=MatrixStyle.ACCENT,
            font=("Segoe UI", 9, "bold"),
        )
        style.configure(
            "Matrix.TCheckbutton",
            background=MatrixStyle.PANEL,
            foreground=MatrixStyle.TEXT,
            focuscolor=MatrixStyle.ACCENT,
        )
        style.map(
            "Matrix.TCheckbutton",
            background=[("active", MatrixStyle.PANEL)],
            foreground=[("active", "#f2fff2")],
        )
        style.configure(
            "Matrix.Horizontal.TScale",
            background=MatrixStyle.PANEL_2,
            troughcolor="#0d1a0d",
            bordercolor=MatrixStyle.BORDER,
            lightcolor=MatrixStyle.BORDER,
            darkcolor=MatrixStyle.BORDER,
        )
        style.configure(
            "Matrix.TScrollbar",
            background=MatrixStyle.PANEL_2,
            troughcolor="#0d1a0d",
            bordercolor=MatrixStyle.BORDER,
            arrowcolor=MatrixStyle.ACCENT,
        )
        style.configure(
            "Matrix.TSeparator",
            background=MatrixStyle.BORDER,
        )

    def on_escape(self, _event=None):
        if self.fullscreen:
            self.set_fullscreen(False)

    def set_fullscreen(self, value):
        self.fullscreen = value
        self.root.attributes("-fullscreen", value)

        if value:
            self.hide_controls()
        else:
            self.show_controls()

        self.fullscreen_button.config(text="Windowed" if value else "Run Fullscreen")

    def toggle_fullscreen(self):
        self.set_fullscreen(not self.fullscreen)

    def hide_controls(self):
        if self.controls_visible:
            self.control_outer.grid_remove()
            self.controls_visible = False

    def show_controls(self):
        if not self.controls_visible:
            self.control_outer.grid()
            self.controls_visible = True

    def add_slider(self, parent, text, from_, to, initial, command, is_int=False):
        wrap = ttk.Frame(parent, style="Matrix.TFrame")
        wrap.pack(fill="x", pady=2)

        row = ttk.Frame(wrap, style="Matrix.TFrame")
        row.pack(fill="x")

        ttk.Label(row, text=text, style="Matrix.TLabel").pack(side="left")
        value_label = ttk.Label(row, text=str(initial), style="MatrixSub.TLabel")
        value_label.pack(side="right")

        def on_change(v):
            value = float(v)
            if is_int:
                value = int(round(value))
                value_label.config(text=str(value))
            else:
                value_label.config(text=f"{value:.2f}")
            command(value)

        scale = ttk.Scale(
            wrap,
            from_=from_,
            to=to,
            command=on_change,
            style="Matrix.Horizontal.TScale"
        )
        scale.set(initial)
        scale.pack(fill="x", pady=(1, 0))
        return scale

    def add_range_pair(self, parent, title, min_value, max_value, from_, to, setter_min, setter_max, is_int=False):
        box = CompactSection(parent, title)

        self.add_slider(
            box,
            "Min",
            from_,
            to,
            min_value,
            setter_min,
            is_int=is_int
        )

        self.add_slider(
            box,
            "Max",
            from_,
            to,
            max_value,
            setter_max,
            is_int=is_int
        )

    def add_separator(self, parent):
        ttk.Separator(parent, orient="horizontal", style="Matrix.TSeparator").pack(fill="x", pady=5)

    def collect_preset(self):
        data = {}
        for field in PRESET_FIELDS:
            if hasattr(self.renderer, field):
                data[field] = getattr(self.renderer, field)
        return data

    def apply_preset(self, data):
        for field, value in data.items():
            if hasattr(self.renderer, field):
                setattr(self.renderer, field, value)

        self.fix_ranges()
        self.renderer.reset()
        self.renderer.ensure_layers()

    def save_preset(self):
        self.fix_ranges()
        preset = self.collect_preset()

        path = filedialog.asksaveasfilename(
            title="Save Matrix Preset",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            Path(path).write_text(json.dumps(preset, indent=2), encoding="utf-8")
        except Exception as exc:
            messagebox.showerror("Save Preset", f"Could not save preset:\n{exc}")

    def load_preset(self):
        path = filedialog.askopenfilename(
            title="Load Matrix Preset",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not path:
            return

        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            self.apply_preset(data)
        except Exception as exc:
            messagebox.showerror("Load Preset", f"Could not load preset:\n{exc}")

    def build_controls(self, parent):
        r = self.renderer

        header = ttk.Frame(parent, style="Matrix.TFrame")
        header.pack(fill="x", pady=(0, 4))

        ttk.Label(
            header,
            text="MATRIX CONTROL",
            style="MatrixHeader.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            header,
            text="Live tuner / presets / fullscreen",
            style="MatrixSub.TLabel"
        ).pack(anchor="w", pady=(0, 2))

        buttons = ttk.Frame(parent, style="Matrix.TFrame")
        buttons.pack(fill="x", pady=(0, 4))

        self.run_button = ttk.Button(
            buttons,
            text="Run",
            command=self.toggle_run,
            style="Matrix.TButton"
        )
        self.run_button.pack(side="left", padx=(0, 4))

        ttk.Button(
            buttons,
            text="Reset",
            command=self.renderer.reset,
            style="Matrix.TButton"
        ).pack(side="left", padx=(0, 4))

        self.fullscreen_button = ttk.Button(
            buttons,
            text="Run Fullscreen",
            command=self.toggle_fullscreen,
            style="Matrix.TButton"
        )
        self.fullscreen_button.pack(side="left", padx=(0, 4))

        buttons2 = ttk.Frame(parent, style="Matrix.TFrame")
        buttons2.pack(fill="x", pady=(0, 4))

        ttk.Button(
            buttons2,
            text="Save Preset",
            command=self.save_preset,
            style="Matrix.TButton"
        ).pack(side="left", padx=(0, 4))

        ttk.Button(
            buttons2,
            text="Load Preset",
            command=self.load_preset,
            style="Matrix.TButton"
        ).pack(side="left", padx=(0, 4))

        self.add_separator(parent)

        global_box = CompactSection(parent, "Global")

        self.add_slider(
            global_box,
            "Layer Count",
            1,
            25,
            getattr(r, "layer_count", 7),
            lambda v: setattr(r, "layer_count", int(round(v))),
            is_int=True
        )

        self.add_slider(
            global_box,
            "Slot Spacing",
            20,
            60,
            getattr(r, "slot", 34),
            lambda v: setattr(r, "slot", int(round(v))),
            is_int=True
        )

        self.add_slider(
            global_box,
            "Density",
            0.10,
            1.20,
            getattr(r, "density", 0.55),
            lambda v: setattr(r, "density", float(v)),
            is_int=False
        )

        mix_box = CompactSection(parent, "Stream Mix %")

        self.add_slider(
            mix_box,
            "Kind 1 - Classic",
            0,
            100,
            getattr(r, "stream_kind_1_pct", 25.0),
            lambda v: setattr(r, "stream_kind_1_pct", float(v)),
            is_int=True
        )

        self.add_slider(
            mix_box,
            "Kind 2 - Fast Bullets",
            0,
            100,
            getattr(r, "stream_kind_2_pct", 25.0),
            lambda v: setattr(r, "stream_kind_2_pct", float(v)),
            is_int=True
        )

        self.add_slider(
            mix_box,
            "Kind 3 - Far Dim",
            0,
            100,
            getattr(r, "stream_kind_3_pct", 25.0),
            lambda v: setattr(r, "stream_kind_3_pct", float(v)),
            is_int=True
        )

        self.add_slider(
            mix_box,
            "Kind 4 - Random Trail",
            0,
            100,
            getattr(r, "stream_kind_4_pct", 25.0),
            lambda v: setattr(r, "stream_kind_4_pct", float(v)),
            is_int=True
        )

        self.add_slider(
            global_box,
            "Frame Delay ms",
            10,
            50,
            getattr(r, "frame_delay_ms", 24),
            lambda v: setattr(r, "frame_delay_ms", int(round(v))),
            is_int=True
        )

        self.add_slider(
            global_box,
            "Fade Trail Alpha",
            4,
            40,
            getattr(r, "trail_alpha", 14),
            lambda v: setattr(r, "trail_alpha", int(round(v))),
            is_int=True
        )

        self.add_slider(
            global_box,
            "Max Visible Tail",
            20,
            300,
            getattr(r, "max_visible_tail", 140),
            lambda v: setattr(r, "max_visible_tail", int(round(v))),
            is_int=True
        )

        layer_box = CompactSection(parent, "Layer Perspective")

        self.add_slider(
            layer_box,
            "Font Shrink %",
            0.00,
            0.20,
            getattr(r, "layer_font_shrink_pct", 0.05),
            lambda v: setattr(r, "layer_font_shrink_pct", float(v)),
            is_int=False
        )

        self.add_slider(
            layer_box,
            "Speed Drop %",
            0.00,
            0.30,
            getattr(r, "layer_speed_drop_pct", 0.10),
            lambda v: setattr(r, "layer_speed_drop_pct", float(v)),
            is_int=False
        )

        self.add_slider(
            layer_box,
            "Density Drop %",
            0.00,
            0.20,
            getattr(r, "layer_density_drop_pct", 0.06),
            lambda v: setattr(r, "layer_density_drop_pct", float(v)),
            is_int=False
        )

        self.add_range_pair(
            parent,
            "Speed Range",
            getattr(r, "speed_min", 90),
            getattr(r, "speed_max", 300),
            10,
            600,
            lambda v: setattr(r, "speed_min", int(round(v))),
            lambda v: setattr(r, "speed_max", int(round(v))),
            is_int=True
        )

        self.add_range_pair(
            parent,
            "Stream Length Range",
            getattr(r, "length_min", 18),
            getattr(r, "length_max", 70),
            1,
            500,
            lambda v: setattr(r, "length_min", int(round(v))),
            lambda v: setattr(r, "length_max", int(round(v))),
            is_int=True
        )

        self.add_range_pair(
            parent,
            "Long Stream Range",
            getattr(r, "long_length_min", 120),
            getattr(r, "long_length_max", 420),
            20,
            1200,
            lambda v: setattr(r, "long_length_min", int(round(v))),
            lambda v: setattr(r, "long_length_max", int(round(v))),
            is_int=True
        )

        behavior_box = CompactSection(parent, "Behavior")

        self.add_slider(
            behavior_box,
            "Long Stream Probability",
            0.00,
            1.00,
            getattr(r, "long_stream_probability", 0.75),
            lambda v: setattr(r, "long_stream_probability", float(v)),
            is_int=False
        )


        self.add_slider(
            behavior_box,
            "Copy Head Probability",
            0.00,
            0.80,
            getattr(r, "copy_head_probability", 0.12),
            lambda v: setattr(r, "copy_head_probability", float(v)),
            is_int=False
        )

        self.add_slider(
            behavior_box,
            "Typewriter Probability",
            0.00,
            1.00,
            getattr(r, "typewriter_probability", 0.18),
            lambda v: setattr(r, "typewriter_probability", float(v)),
            is_int=False
        )

        self.add_range_pair(
            parent,
            "Font Size Range",
            getattr(r, "font_min", 20),
            getattr(r, "font_max", 28),
            6,
            48,
            lambda v: setattr(r, "font_min", int(round(v))),
            lambda v: setattr(r, "font_max", int(round(v))),
            is_int=True
        )

        self.add_range_pair(
            parent,
            "Jitter Range",
            getattr(r, "jitter_min", 0.0),
            getattr(r, "jitter_max", 0.8),
            0.0,
            8.0,
            lambda v: setattr(r, "jitter_min", float(v)),
            lambda v: setattr(r, "jitter_max", float(v)),
            is_int=False
        )

        self.add_range_pair(
            parent,
            "Mutation Range",
            getattr(r, "mutation_min", 0.03),
            getattr(r, "mutation_max", 0.18),
            0.00,
            0.60,
            lambda v: setattr(r, "mutation_min", float(v)),
            lambda v: setattr(r, "mutation_max", float(v)),
            is_int=False
        )

        self.add_range_pair(
            parent,
            "Head Mutation Speed",
            getattr(r, "head_mutation_min", 8.0),
            getattr(r, "head_mutation_max", 40.0),
            1.0,
            80.0,
            lambda v: setattr(r, "head_mutation_min", float(v)),
            lambda v: setattr(r, "head_mutation_max", float(v)),
            is_int=False
        )

        self.add_range_pair(
            parent,
            "Gap Range",
            getattr(r, "gap_min", 0.02),
            getattr(r, "gap_max", 0.10),
            0.00,
            0.80,
            lambda v: setattr(r, "gap_min", float(v)),
            lambda v: setattr(r, "gap_max", float(v)),
            is_int=False
        )

        self.add_range_pair(
            parent,
            "Tail Change Speed",
            getattr(r, "symbol_change_min", 0.05),
            getattr(r, "symbol_change_max", 0.32),
            0.02,
            1.20,
            lambda v: setattr(r, "symbol_change_min", float(v)),
            lambda v: setattr(r, "symbol_change_max", float(v)),
            is_int=False
        )

        self.add_range_pair(
            parent,
            "4th Stream Random Tail Speed",
            getattr(r, "fourth_symbol_change_min", 0.03),
            getattr(r, "fourth_symbol_change_max", 0.50),
            0.01,
            1.20,
            lambda v: setattr(r, "fourth_symbol_change_min", float(v)),
            lambda v: setattr(r, "fourth_symbol_change_max", float(v)),
            is_int=False
        )

        self.add_range_pair(
            parent,
            "Tail Fade Life",
            getattr(r, "fade_life_min", 1.6),
            getattr(r, "fade_life_max", 3.8),
            0.5,
            12.0,
            lambda v: setattr(r, "fade_life_min", float(v)),
            lambda v: setattr(r, "fade_life_max", float(v)),
            is_int=False
        )

        fade_box = CompactSection(parent, "Fade")

        self.add_slider(
            fade_box,
            "Short End Brightness",
            2,
            30,
            getattr(r, "short_tail_end_brightness", 8),
            lambda v: setattr(r, "short_tail_end_brightness", int(round(v))),
            is_int=True
        )

        self.add_slider(
            fade_box,
            "Long End Brightness",
            4,
            80,
            getattr(r, "long_tail_end_brightness", 28),
            lambda v: setattr(r, "long_tail_end_brightness", int(round(v))),
            is_int=True
        )

        self.add_slider(
            fade_box,
            "Long Fade Threshold",
            20,
            400,
            getattr(r, "long_fade_threshold", 120),
            lambda v: setattr(r, "long_fade_threshold", int(round(v))),
            is_int=True
        )

        footer = ttk.Frame(parent, style="Matrix.TFrame")
        footer.pack(fill="x", pady=(6, 0))

        ttk.Label(
            footer,
            text="Esc exits fullscreen • Ctrl+S save • Ctrl+O load • F11 fullscreen",
            style="MatrixSub.TLabel"
        ).pack(anchor="w")

    def toggle_run(self):
        self.fix_ranges()
        self.renderer.toggle()
        self.run_button.config(text="Pause" if self.renderer.running else "Run")

    def fix_ranges(self):
        r = self.renderer

        if r.layer_count < 1:
            r.layer_count = 1
        if r.layer_count > 25:
            r.layer_count = 25

        if r.speed_max < r.speed_min:
            r.speed_max = r.speed_min

        if r.length_max < r.length_min:
            r.length_max = r.length_min

        if r.long_length_max < r.long_length_min:
            r.long_length_max = r.long_length_min

        if r.font_max < r.font_min:
            r.font_max = r.font_min

        if r.jitter_max < r.jitter_min:
            r.jitter_max = r.jitter_min

        if r.mutation_max < r.mutation_min:
            r.mutation_max = r.mutation_min

        if r.head_mutation_max < r.head_mutation_min:
            r.head_mutation_max = r.head_mutation_min

        if r.gap_max < r.gap_min:
            r.gap_max = r.gap_min

        if r.symbol_change_max < r.symbol_change_min:
            r.symbol_change_max = r.symbol_change_min

        if r.fourth_symbol_change_max < r.fourth_symbol_change_min:
            r.fourth_symbol_change_max = r.fourth_symbol_change_min

        if r.fade_life_max < r.fade_life_min:
            r.fade_life_max = r.fade_life_min

        if r.long_tail_end_brightness < r.short_tail_end_brightness:
            r.long_tail_end_brightness = r.short_tail_end_brightness

        if r.long_fade_threshold < 1:
            r.long_fade_threshold = 1

        if r.max_visible_tail < 1:
            r.max_visible_tail = 1

        if r.frame_delay_ms < 1:
            r.frame_delay_ms = 1


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()