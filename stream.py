import random


class TrailGlyph:
    def __init__(self, symbol="", mode="mutate", ttl=2.0, mutate_interval=0.15):
        self.symbol = symbol
        self.mode = mode
        self.ttl = ttl
        self.age = 0.0
        self.mutate_interval = mutate_interval
        self.time_since_change = 0.0

    def update(self, dt, symbol_source):
        self.age += dt

        if self.mode != "mutate":
            return

        self.time_since_change += dt
        while self.time_since_change >= self.mutate_interval:
            self.symbol = symbol_source.random()
            self.time_since_change -= self.mutate_interval

    @property
    def alive(self):
        return self.age < self.ttl

    @property
    def fade_ratio(self):
        if self.ttl <= 0:
            return 0.0
        return max(0.0, 1.0 - self.age / self.ttl)


class BaseStream:
    stream_kind = "base"

    def __init__(self, x, y, renderer, profile):
        self.renderer = renderer
        self.profile = profile
        self.x = x
        self.y = y

        self.font_size = random.randint(profile.font_min, profile.font_max)
        self.spacing_px = random.randint(profile.spacing_px_min, profile.spacing_px_max)
        self.slot = max(1, self.font_size + self.spacing_px)

        self.jitter = random.uniform(profile.jitter_min, profile.jitter_max)
        self.speed = random.uniform(profile.speed_min, profile.speed_max)

        # Disable intentionally empty trail cells so these streams stay continuous.
        self.gap_chance = 0.0

        self.head_mutations_per_second = random.uniform(
            profile.head_mutation_min,
            profile.head_mutation_max,
        )
        self.head_mutation_interval = 1.0 / max(0.001, self.head_mutations_per_second)
        self.head_mutation_timer = 0.0

        if random.random() < profile.long_stream_probability:
            self.length = random.randint(profile.long_length_min, profile.long_length_max)
        else:
            self.length = random.randint(profile.length_min, profile.length_max)

        self.head_x_offset = random.uniform(-self.jitter, self.jitter)
        self.tail_x_offset = random.uniform(-self.jitter, self.jitter)

        self.head_symbol = renderer.symbol_source.random()
        self.last_step = None
        self.trail = []
        self.build_initial_trail()

    def build_initial_trail(self):
        self.trail = [self.make_random_glyph() for _ in range(max(0, self.length - 1))]

    def make_random_glyph(self):
        p = self.profile
        roll = random.random()

        if roll < p.copy_head_probability:
            return TrailGlyph(
                symbol=self.head_symbol,
                mode="fixed",
                ttl=random.uniform(p.fade_life_min, p.fade_life_max),
            )

        return TrailGlyph(
            symbol=self.renderer.symbol_source.random(),
            mode="mutate",
            ttl=random.uniform(p.fade_life_min, p.fade_life_max),
            mutate_interval=random.uniform(p.symbol_change_min, p.symbol_change_max),
        )

    def stamp_head_into_trail(self):
        if random.random() > self.profile.typewriter_probability:
            return

        glyph = TrailGlyph(
            symbol=self.head_symbol,
            mode="fixed",
            ttl=random.uniform(self.profile.fade_life_min, self.profile.fade_life_max),
        )
        self.trail.insert(0, glyph)

        max_tail = max(0, self.length - 1)
        if len(self.trail) > max_tail:
            self.trail = self.trail[:max_tail]

    def update_head_mutation(self, dt):
        self.head_mutation_timer += dt
        while self.head_mutation_timer >= self.head_mutation_interval:
            self.head_symbol = self.renderer.symbol_source.random()
            self.head_mutation_timer -= self.head_mutation_interval

    def update(self, dt):
        self.y += self.speed * dt
        self.update_head_mutation(dt)

        current_step = int(self.y // self.slot)
        if self.last_step is None:
            self.last_step = current_step

        if current_step != self.last_step:
            self.last_step = current_step
            self.stamp_head_into_trail()
            self.trail.insert(0, self.make_random_glyph())

            max_tail = max(0, self.length - 1)
            if len(self.trail) > max_tail:
                self.trail = self.trail[:max_tail]

        for glyph in self.trail:
            glyph.update(dt, self.renderer.symbol_source)

    def head_position(self):
        return self.x + self.head_x_offset, self.y

    def tail_position(self, index):
        return self.x + self.tail_x_offset, self.y - index * self.slot

    def tail_end_brightness(self):
        p = self.profile
        if self.length >= p.long_fade_threshold:
            return p.long_tail_end_brightness

        mix = self.length / max(1, p.long_fade_threshold)
        return int(
            p.short_tail_end_brightness
            + (p.long_tail_end_brightness - p.short_tail_end_brightness) * mix
        )

    def draw(self):
        p = self.profile
        head_x, head_y = self.head_position()

        self.draw_glyph(
            head_x,
            head_y,
            self.head_symbol,
            brightness=p.head_brightness,
            font_size=self.font_size,
            is_head=True,
        )

        max_tail = min(len(self.trail), p.max_visible_tail)
        visible_tail_count = max(1, min(self.length - 1, max_tail))
        end_brightness = self.tail_end_brightness()
        fade_per_step = (end_brightness / max(1.0, p.head_brightness)) ** (1.0 / visible_tail_count)

        for i, glyph in enumerate(self.trail[:max_tail], start=1):
            if not glyph.alive:
                continue
            if glyph.symbol == "":
                continue

            x, y = self.tail_position(i)
            if y < -self.slot:
                continue

            positional = p.head_brightness * (fade_per_step ** i)
            lifetime = glyph.fade_ratio
            brightness = max(0, min(255, int(positional * lifetime)))

            if brightness < p.min_draw_brightness:
                continue

            self.draw_glyph(
                x,
                y,
                glyph.symbol,
                brightness=brightness,
                font_size=self.font_size,
                is_head=False,
            )

    def draw_glyph(self, x, y, text, brightness, font_size, is_head=False):
        c = self.renderer.canvas
        font = (self.profile.font_family, font_size, self.profile.font_weight)

        if is_head:
            core = self.profile.head_core_color
            glow_inner = self.profile.head_inner_glow_color
            glow_outer = self.profile.head_outer_glow_color
            glow_tail = self.profile.head_tail_glow_color

            for ox, oy in self.profile.head_inner_offsets:
                c.create_text(
                    x + ox,
                    y + oy,
                    text=text,
                    fill=glow_inner,
                    font=font,
                    tags="glyph_head",
                )

            for ox, oy in self.profile.head_outer_offsets:
                c.create_text(
                    x + ox,
                    y + oy,
                    text=text,
                    fill=glow_outer,
                    font=font,
                    tags="glyph_head",
                )

            for ox, oy in self.profile.head_tail_offsets:
                c.create_text(
                    x + ox,
                    y + oy,
                    text=text,
                    fill=glow_tail,
                    font=font,
                    tags="glyph_head",
                )

            c.create_text(
                x,
                y + self.profile.head_core_offset_y,
                text=text,
                fill=glow_inner,
                font=font,
                tags="glyph_head",
            )
            c.create_text(
                x,
                y,
                text=text,
                fill=core,
                font=font,
                tags="glyph_head",
            )
            return

        g = max(0, min(255, brightness))
        core = f"#00{g:02x}00"
        glow_outer_g = max(0, min(255, int(g * self.profile.tail_glow_scale)))
        glow_outer = f"#00{glow_outer_g:02x}00"

        for ox, oy in self.profile.tail_glow_offsets:
            c.create_text(
                x + ox,
                y + oy,
                text=text,
                fill=glow_outer,
                font=font,
                tags="glyph_tail",
            )

        c.create_text(
            x,
            y,
            text=text,
            fill=core,
            font=font,
            tags="glyph_tail",
        )


class Stream(BaseStream):
    stream_kind = "classic"
