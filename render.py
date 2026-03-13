import random
import tkinter as tk
from types import SimpleNamespace

from stream import Stream
from stream_fast import StreamFast
from stream_far import StreamFar
from stream_fourth import StreamFourth
from symbols import SymbolSource


STREAM_CLASS_MAP = {
    1: Stream,
    2: StreamFast,
    3: StreamFar,
    4: StreamFourth,
}


def scale_hex_color(hex_color, scale):
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return "#00ff00"

    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)

    r = max(0, min(255, int(r * scale)))
    g = max(0, min(255, int(g * scale)))
    b = max(0, min(255, int(b * scale)))

    return f"#{r:02x}{g:02x}{b:02x}"


class Renderer:
    def __init__(self, parent):
        self.canvas = tk.Canvas(parent, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.symbol_source = SymbolSource()

        self.slot = 34
        self.density = 0.55

        self.layer_count = 7
        self.layer_font_shrink_pct = 0.05
        self.layer_speed_drop_pct = 0.10
        self.layer_density_drop_pct = 0.06

        self.speed_min = 90
        self.speed_max = 300

        self.length_min = 18
        self.length_max = 70

        self.long_stream_probability = 0.75
        self.long_length_min = 120
        self.long_length_max = 420

        self.font_min = 20
        self.font_max = 28

        self.jitter_min = 0.0
        self.jitter_max = 0.8

        self.mutation_min = 0.03
        self.mutation_max = 0.18

        self.head_mutation_min = 8.0
        self.head_mutation_max = 40.0
        self.head_mutation_floor_threshold = 10.0
        self.head_mutation_floor_value = 30.0

        self.gap_min = 0.02
        self.gap_max = 0.10

        self.copy_head_probability = 0.12
        self.typewriter_probability = 0.18
        self.symbol_change_min = 0.05
        self.symbol_change_max = 0.32
        self.fourth_symbol_change_min = 0.03
        self.fourth_symbol_change_max = 0.50

        self.fade_life_min = 1.6
        self.fade_life_max = 3.8

        self.head_brightness = 255
        self.short_tail_end_brightness = 8
        self.long_tail_end_brightness = 28
        self.long_fade_threshold = 120

        self.head_core_color = "#f8fff8"
        self.head_inner_glow_color = "#e4ffe4"
        self.head_outer_glow_color = "#8cff8c"
        self.head_tail_glow_color = "#36ff6f"

        self.trail_alpha = 14

        self.max_visible_tail = 140
        self.frame_delay_ms = 24

        self.max_length_screen_factor = 2.0

        self.min_spawn_distance_ratio = 0.72
        self.background_spacing_drop_pct = 0.06

        # Stream spacing: keep glyphs separated by a small pixel gap, independent of font size.
        self.spacing_px_min = 2
        self.spacing_px_max = 5

        # Drawing defaults expected by stream.py
        self.font_family = "Consolas"
        self.font_weight = "normal"
        self.min_draw_brightness = 6
        self.head_core_offset_y = 0
        self.head_inner_offsets = ((0, 1),)
        self.head_outer_offsets = ((-1, 0), (1, 0), (0, -1))
        self.head_tail_offsets = ((0, 2),)
        self.tail_glow_offsets = ((-1, 0), (1, 0))
        self.tail_glow_scale = 0.55

        # Lateral drift disabled by default to prevent tail overlap.
        self.tail_drift_per_step = 0.0
        self.spawn_attempts_per_stream = 24
        self.spawn_y_top_factor = 2.2
        self.column_respawn_delay_min = 0.05
        self.column_respawn_delay_max = 1.20

        self.stream_kind_1_pct = 25.0
        self.stream_kind_2_pct = 25.0
        self.stream_kind_3_pct = 25.0
        self.stream_kind_4_pct = 25.0

        self.running = False
        self.last = None
        self.after_id = None
        self.time_s = 0.0

        self.layer_profiles = []
        self.layer_streams = []
        self.spawn_cooldowns = []
        self._layer_signature = None

    def current_layer_signature(self):
        return (
            self.layer_count,
            self.layer_font_shrink_pct,
            self.layer_speed_drop_pct,
            self.layer_density_drop_pct,
            self.slot,
            self.density,
            self.speed_min,
            self.speed_max,
            self.length_min,
            self.length_max,
            self.long_stream_probability,
            self.long_length_min,
            self.long_length_max,
            self.font_min,
            self.font_max,
            self.jitter_min,
            self.jitter_max,
            self.mutation_min,
            self.mutation_max,
            self.head_mutation_min,
            self.head_mutation_max,
            self.head_mutation_floor_threshold,
            self.head_mutation_floor_value,
            self.gap_min,
            self.gap_max,
            self.copy_head_probability,
            self.typewriter_probability,
            self.symbol_change_min,
            self.symbol_change_max,
            self.fourth_symbol_change_min,
            self.fourth_symbol_change_max,
            self.fade_life_min,
            self.fade_life_max,
            self.head_brightness,
            self.short_tail_end_brightness,
            self.long_tail_end_brightness,
            self.long_fade_threshold,
            self.max_visible_tail,
            self.head_core_color,
            self.head_inner_glow_color,
            self.head_outer_glow_color,
            self.head_tail_glow_color,
            self.min_spawn_distance_ratio,
            self.background_spacing_drop_pct,
            self.spawn_attempts_per_stream,
            self.spawn_y_top_factor,
            self.column_respawn_delay_min,
            self.column_respawn_delay_max,
            self.stream_kind_1_pct,
            self.stream_kind_2_pct,
            self.stream_kind_3_pct,
            self.stream_kind_4_pct,
        )

    def rebuild_layers(self):
        count = max(1, min(25, int(self.layer_count)))
        self.layer_profiles = []

        for idx in range(count):
            size_scale = max(0.18, 1.0 - (self.layer_font_shrink_pct * idx))
            speed_scale = max(0.12, 1.0 - (self.layer_speed_drop_pct * idx))
            density_scale = max(0.18, 1.0 - (self.layer_density_drop_pct * idx))
            brightness_scale = max(0.18, 1.0 - 0.09 * idx)
            spacing_scale = max(0.35, 1.0 - (self.background_spacing_drop_pct * idx))

            font_min = max(6, int(round(self.font_min * size_scale)))
            font_max = max(font_min, int(round(self.font_max * size_scale)))

            speed_min = max(5.0, self.speed_min * speed_scale)
            speed_max = max(speed_min, self.speed_max * speed_scale)

            head_brightness = max(40, int(self.head_brightness * brightness_scale))

            profile = SimpleNamespace(
                layer_index=idx,
                slot=self.slot,
                density_scale=density_scale,
                spacing_scale=spacing_scale,
                font_min=font_min,
                font_max=font_max,
                speed_min=speed_min,
                speed_max=speed_max,
                jitter_min=self.jitter_min,
                jitter_max=self.jitter_max,
                mutation_min=self.mutation_min,
                mutation_max=self.mutation_max,
                head_mutation_min=self.head_mutation_min,
                head_mutation_max=self.head_mutation_max,
                head_mutation_floor_threshold=self.head_mutation_floor_threshold,
                head_mutation_floor_value=self.head_mutation_floor_value,
                gap_min=self.gap_min,
                gap_max=self.gap_max,
                copy_head_probability=self.copy_head_probability,
                typewriter_probability=self.typewriter_probability,
                symbol_change_min=self.symbol_change_min,
                symbol_change_max=self.symbol_change_max,
                fourth_symbol_change_min=self.fourth_symbol_change_min,
                fourth_symbol_change_max=self.fourth_symbol_change_max,
                fade_life_min=self.fade_life_min,
                fade_life_max=self.fade_life_max,
                head_brightness=head_brightness,
                short_tail_end_brightness=max(2, int(self.short_tail_end_brightness * brightness_scale)),
                long_tail_end_brightness=max(4, int(self.long_tail_end_brightness * brightness_scale)),
                long_fade_threshold=self.long_fade_threshold,
                max_visible_tail=self.max_visible_tail,
                length_min=self.length_min,
                length_max=self.length_max,
                long_stream_probability=self.long_stream_probability,
                long_length_min=self.long_length_min,
                long_length_max=self.long_length_max,
                head_core_color=scale_hex_color(self.head_core_color, 0.72 + 0.28 * brightness_scale),
                head_inner_glow_color=scale_hex_color(self.head_inner_glow_color, 0.68 + 0.32 * brightness_scale),
                head_outer_glow_color=scale_hex_color(self.head_outer_glow_color, 0.55 + 0.45 * brightness_scale),
                head_tail_glow_color=scale_hex_color(self.head_tail_glow_color, 0.45 + 0.55 * brightness_scale),
                spacing_px_min=max(2, int(round(self.spacing_px_min * spacing_scale))),
                spacing_px_max=max(
                    max(2, int(round(self.spacing_px_min * spacing_scale))),
                    int(round(self.spacing_px_max * spacing_scale)),
                ),
                font_family=self.font_family,
                font_weight=self.font_weight,
                min_draw_brightness=self.min_draw_brightness,
                head_core_offset_y=self.head_core_offset_y,
                head_inner_offsets=self.head_inner_offsets,
                head_outer_offsets=self.head_outer_offsets,
                head_tail_offsets=self.head_tail_offsets,
                tail_glow_offsets=self.tail_glow_offsets,
                tail_glow_scale=self.tail_glow_scale,
                tail_drift_per_step=self.tail_drift_per_step,
            )
            self.layer_profiles.append(profile)

        self.layer_streams = [[] for _ in range(count)]
        self.spawn_cooldowns = [0.0 for _ in range(count)]
        self._layer_signature = self.current_layer_signature()

    def ensure_layers(self):
        sig = self.current_layer_signature()
        if sig != self._layer_signature:
            self.rebuild_layers()

    def reset(self):
        self.canvas.delete("all")
        self.last = None
        self.time_s = 0.0
        self.rebuild_layers()

    def start(self):
        if self.running:
            return
        self.running = True
        self.last = None
        self.tick()

    def stop(self):
        self.running = False
        if self.after_id is not None:
            self.canvas.after_cancel(self.after_id)
            self.after_id = None

    def toggle(self):
        if self.running:
            self.stop()
        else:
            self.start()

    def min_spawn_distance_for_profile(self, profile):
        return max(8.0, self.slot * self.min_spawn_distance_ratio * profile.spacing_scale)

    def x_is_clear(self, x, streams, min_distance):
        for stream in streams:
            if abs(stream.x - x) < min_distance:
                return False
        return True

    def random_spawn_x(self, width):
        margin = self.slot * 0.5
        left = margin
        right = max(left + 1, width - margin)
        return random.uniform(left, right)

    def pick_stream_kind(self):
        weights = [
            max(0.0, self.stream_kind_1_pct),
            max(0.0, self.stream_kind_2_pct),
            max(0.0, self.stream_kind_3_pct),
            max(0.0, self.stream_kind_4_pct),
        ]
        total = sum(weights)
        if total <= 0.0:
            return 1
        roll = random.uniform(0.0, total)
        cursor = 0.0
        for idx, weight in enumerate(weights, start=1):
            cursor += weight
            if roll <= cursor:
                return idx
        return 4

    def make_stream(self, x, y, profile):
        kind = self.pick_stream_kind()
        cls = STREAM_CLASS_MAP.get(kind, Stream)
        return cls(x, y, self, profile)

    def spawn_streams_for_layer(self, profile, layer_idx):
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())
        slot = max(1, self.slot)

        approx_capacity = max(1, int(width / max(1.0, self.min_spawn_distance_for_profile(profile))))
        target = min(approx_capacity, int(approx_capacity * self.density * profile.density_scale))
        target = max(1, target)

        streams = self.layer_streams[layer_idx]

        if self.time_s < self.spawn_cooldowns[layer_idx]:
            return

        max_screen_length = max(
            profile.length_max,
            profile.long_length_max,
            int((height * self.max_length_screen_factor) / slot)
        )

        min_distance = self.min_spawn_distance_for_profile(profile)

        while len(streams) < target:
            chosen_x = None

            for _ in range(self.spawn_attempts_per_stream):
                candidate_x = self.random_spawn_x(width)
                if self.x_is_clear(candidate_x, streams, min_distance):
                    chosen_x = candidate_x
                    break

            if chosen_x is None:
                self.spawn_cooldowns[layer_idx] = self.time_s + random.uniform(
                    self.column_respawn_delay_min,
                    self.column_respawn_delay_max
                )
                break

            y = random.uniform(-height * self.spawn_y_top_factor, -slot)

            stream = self.make_stream(chosen_x, y, profile)

            if stream.length > max_screen_length:
                stream.length = max_screen_length
                stream.trail = stream.trail[:max(0, stream.length - 1)]

            streams.append(stream)

    def draw_fade_overlay(self):
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())

        if self.trail_alpha <= 8:
            stipple = "gray12"
        elif self.trail_alpha <= 16:
            stipple = "gray25"
        elif self.trail_alpha <= 28:
            stipple = "gray50"
        else:
            stipple = "gray75"

        self.canvas.delete("fade")
        self.canvas.create_rectangle(
            0,
            0,
            width,
            height,
            fill="#000000",
            outline="",
            stipple=stipple,
            tags="fade",
        )

    def tick(self):
        if not self.running:
            return

        self.ensure_layers()

        now = int(self.canvas.winfo_toplevel().tk.call("clock", "milliseconds"))

        if self.last is None:
            dt = 0.016
        else:
            dt = max(0.001, min(0.05, (now - self.last) / 1000.0))

        self.last = now
        self.time_s += dt

        for idx, profile in enumerate(self.layer_profiles):
            self.spawn_streams_for_layer(profile, idx)

        self.canvas.delete("glyph_head")
        self.canvas.delete("glyph_tail")
        self.draw_fade_overlay()

        height = self.canvas.winfo_height()

        for idx in range(len(self.layer_profiles) - 1, -1, -1):
            alive = []

            for stream in self.layer_streams[idx]:
                stream.update(dt)
                stream.draw()

                if stream.y < height + 500:
                    alive.append(stream)
                else:
                    self.spawn_cooldowns[idx] = min(
                        self.spawn_cooldowns[idx],
                        self.time_s + random.uniform(
                            self.column_respawn_delay_min,
                            self.column_respawn_delay_max
                        )
                    ) if self.spawn_cooldowns[idx] > self.time_s else self.time_s + random.uniform(
                        self.column_respawn_delay_min,
                        self.column_respawn_delay_max
                    )

            self.layer_streams[idx] = alive

        self.after_id = self.canvas.after(self.frame_delay_ms, self.tick)
