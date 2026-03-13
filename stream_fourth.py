import random

from stream import Stream, TrailGlyph


class RandomSpeedTrailGlyph(TrailGlyph):
    def __init__(self, *args, min_interval=0.03, max_interval=0.45, **kwargs):
        super().__init__(*args, **kwargs)
        self.min_interval = min_interval
        self.max_interval = max(max_interval, min_interval)
        self.mutate_interval = random.uniform(self.min_interval, self.max_interval)

    def update(self, dt, symbol_source):
        self.age += dt

        if self.mode != "mutate":
            return

        self.time_since_change += dt
        while self.time_since_change >= self.mutate_interval:
            self.symbol = symbol_source.random()
            self.time_since_change -= self.mutate_interval
            self.mutate_interval = random.uniform(self.min_interval, self.max_interval)


class StreamFourth(Stream):
    """
    Fourth stream kind based on the current rendition, but with trail symbols
    changing at random speeds that keep shifting over time.
    """

    def __init__(self, x, y, renderer, profile):
        super().__init__(x, y, renderer, profile)
        self.gap_chance = min(0.35, self.gap_chance * 0.7)
        self.speed *= random.uniform(0.92, 1.12)
        self.head_mutation_interval *= random.uniform(0.75, 1.15)

    def make_random_glyph(self):
        p = self.profile
        roll = random.random()

        if roll < self.gap_chance:
            return RandomSpeedTrailGlyph(
                symbol="",
                mode="empty",
                ttl=random.uniform(p.fade_life_min, p.fade_life_max),
                min_interval=p.fourth_symbol_change_min,
                max_interval=p.fourth_symbol_change_max,
            )

        if roll < self.gap_chance + p.copy_head_probability:
            return RandomSpeedTrailGlyph(
                symbol=self.head_symbol,
                mode="fixed",
                ttl=random.uniform(p.fade_life_min, p.fade_life_max),
                min_interval=p.fourth_symbol_change_min,
                max_interval=p.fourth_symbol_change_max,
            )

        return RandomSpeedTrailGlyph(
            symbol=self.renderer.symbol_source.random(),
            mode="mutate",
            ttl=random.uniform(p.fade_life_min, p.fade_life_max),
            min_interval=p.fourth_symbol_change_min,
            max_interval=p.fourth_symbol_change_max,
        )
