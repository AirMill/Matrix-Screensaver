from stream import BaseStream


class FastBulletStream(BaseStream):
    stream_kind = "fast"

    def __init__(self, x, y, renderer, profile):
        super().__init__(x, y, renderer, profile)
        self.gap_chance = 0.0

    def tail_position(self, index):
        drift = self.tail_x_offset + index * self.profile.tail_drift_per_step
        return self.x + drift, self.y - index * self.slot


class StreamFast(FastBulletStream):
    pass
