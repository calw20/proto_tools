#IR Decoder Tools
# Cal Wing, Nov 25

from typing import Any, Optional, Type
from ..pronto import ProntoCode

from .sony import SonySequence


if __name__ == "__main__":
    # Sony Power On Code
    # 0100100111010 0101110
    code1 = "0000 0067 0000 0015 0060 0018 0018 0018 0030 0018 0030 0018 0030 0018 0018 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 0018 0030 0018 0030 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 03f6"
    
    full_code_test = ProntoCode(code1, SonySequence)
    
    print(full_code_test.bps2.raw_code)

    print(full_code_test.bps2.decode())
    # 01001001110100101110

    print(full_code_test.bps2.protocol_decode())
    
    pass