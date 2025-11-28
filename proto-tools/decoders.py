#IR Decoder Tools
# Cal Wing, Nov 25

from .pronto import BurstPair, BurstPairSequence, ProntoCode
from .pronto import chunk_code

class SonyBitBurstPair(BurstPair):
    ONE_BURST  = (48, 24)
    ZERO_BURST = (24, 24)
class SonyLeadBurstPair(BurstPair):
    ONE_BURST  = (96, 24)
    ZERO_BURST = (24, 1024)
    LEAD_BURST = True

class SonySequence(BurstPairSequence):
    pass


if __name__ == "__main__":
    # Sony Power On Code
    code1 = "0000 0067 0000 0015 0060 0018 0018 0018 0030 0018 0030 0018 0030 0018 0018 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 0018 0030 0018 0030 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 03f6"
    
    full_code_test = ProntoCode(code1)
    print(full_code_test)
    pass