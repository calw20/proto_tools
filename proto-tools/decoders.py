#IR Decoder Tools
# Cal Wing, Nov 25

from .pronto import ProntoCode, BurstPair

class SonyBitBurstPair(BurstPair):
    ONE_BURST  = (48, 24)
    ZERO_BURST = (24, 24)


class DenonBurstPair(BurstPair):
    ONE_BURST  = (0, 0)
    ZERO_BURST = (0, 0)