# Denon IR Protocol Decoder

from typing import Iterable
from ..pronto import BurstPair, BurstPairSequence, ProntoCode

class DenonBitBurstPair(BurstPair):
    ONE_BURST  = (10, 70)
    ZERO_BURST = (10, 30)

class DenonLeadBurstPair(BurstPair):
    ONE_BURST  = (10, 1657)
    ZERO_BURST = (0, 0)
    LEAD_BURST = True

class DenonSequence(BurstPairSequence):
    BIT_BP      = DenonBitBurstPair
    LEAD_IN_BP  = DenonLeadBurstPair
    LEAD_OUT_BP = None #DenonLeadBurstPair
    
    @classmethod
    def pair_loader(cls, raw_code) -> list[BurstPair]:
        assert cls.LEAD_IN_BP # This is to make pylint happy

        pairs: list[BurstPair] = []
        
        for i in range(0, len(raw_code), 2):
            pair = cls.BIT_BP(
                        on  = raw_code[i], 
                        off = raw_code[i+1]
                    )
            
            if pair.decode() is None:
                pair = cls.LEAD_IN_BP(
                        on  = raw_code[i], 
                        off = raw_code[i+1]
                )
            
            pairs.append(pair)

        return pairs

    def decode(self) -> str:
        out_str = super().decode()
        return f"{out_str[:15]} {out_str[15:]}"

    @property
    def data(self) -> str:
        return self.decode().split()[0]

    @property
    def data_lsb(self) -> str:
        return self.decode().split()[1]

if __name__ == "__main__":
    # Denon Power On Code
    code1 = "0000 006D 0000 0020 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0046 000A 001E 000A 001E 000A 0679 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0046 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0679"
    
    # Denon Power Off Code
    code2 = "0000 006D 0000 0020 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0046 000A 001E 000A 001E 000A 0679 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 001E 000A 0046 000A 0046 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0679"

    full_code_test = ProntoCode(code1, DenonSequence)
    
    print(full_code_test.bps2.raw_code)

    print(full_code_test.bps2.decode())

    #print(full_code_test.bps2.protocol_decode())
    
    pass