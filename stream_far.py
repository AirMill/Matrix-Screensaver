from stream import BaseStream


class FarDimStream(BaseStream):
    stream_kind = "far"

    def __init__(self, x, y, renderer, profile):
        super().__init__(x, y, renderer, profile)
        self.gap_chance = 0.0


class StreamFar(FarDimStream):
    pass
