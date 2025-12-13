# Denon IR Protocol Decoders

from typing import Any, Iterable, Optional
from ..pronto import BurstPair, BurstPairSequence, ProntoCode
from .kaseikyo import KaseikyoSequence

# Dennon Classic Protocol
class DenonBitBurstPair(BurstPair):
    ONE_BURST  = (10, 70)
    ZERO_BURST = (10, 30)

class DenonLeadBurstPair(BurstPair):
    ONE_BURST  = (10, 1657)
    ZERO_BURST = (0, 0)
    LEAD_BURST = True

class DenonSequence(BurstPairSequence):
    BIT_BP      = DenonBitBurstPair
    LEAD_IN_BP  = DenonLeadBurstPair # Only the one type of spacer
    LEAD_OUT_BP = None
    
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

    def hex_decode(self) -> tuple[str, str]:
        data = self.decode().split()
        data = int(data[0], 2), int(data[1], 2)

        return hex(data[0]), hex(data[1])

    @property
    def data(self) -> str:
        return self.decode().split()[0]

    @property
    def data_lsb(self) -> str:
        return self.decode().split()[1]
    


# Denon Not Classic
class Denon_KaseikyoSequence(KaseikyoSequence):
    KASEIKYO_VENDOR_ID_CODE = 0x3254

class Denon_KaseikyoPronto(ProntoCode):
    BP_SEQ = Denon_KaseikyoSequence
    CARRIER_FREQ_MULT = 109

    @classmethod
    def protocol_encode(cls, cmd: int, address: int):
        bps1 = cls.BP_SEQ.protocol_encode(cmd, address) # Only seems to use the first burst pair

        return cls(bps1=bps1)

if __name__ == "__main__":
    # Denon Power On Code
    code1 = "0000 006D 0000 0020 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0046 000A 001E 000A 001E 000A 0679 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0046 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0679"
    
    # Denon Power Off Code
    code2 = "0000 006D 0000 0020 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0046 000A 001E 000A 001E 000A 0679 000A 001E 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 001E 000A 0046 000A 0046 000A 0046 000A 001E 000A 001E 000A 001E 000A 0046 000A 0046 000A 0679"


    codes = [
        # Vol Up?
        "0000 006D 0032 0000 0080 0042 0010 0010 000F 0011 000F 0032 0010 0010 0010 0031 000F 0011 000F 0032 0010 0010 000F 0011 000F 0032 000F 0011 000F 0011 000F 0032 0010 0031 0010 0010 0010 0010 0010 0010 000F 0011 000F 0011 0010 0010 0010 0010 000F 0011 0010 0031 0010 0010 000F 0032 000F 0011 0010 0010 000F 0011 0010 0010 000F 0011 000F 0011 000F 0011 000F 0032 0010 0031 000F 0032 0010 0010 0010 0031 000F 0011 000F 0011 0010 0010 0010 0010 000F 0032 000F 0032 000F 0011 0010 0031 000F 0011 000F 0032 0010 0010 0010 0181",

        # Vol Down
        "0000 006D 0032 0000 0080 0042 000F 0011 000F 0011 000F 0032 000F 0011 0010 0031 0010 0010 000F 0032 000F 0011 000F 0011 000F 0032 0010 0010 000F 0011 000F 0032 000F 0032 0010 0010 0010 0010 0010 0010 000F 0011 0010 0010 000F 0011 0010 0010 000F 0011 000F 0032 000F 0011 0010 0031 000F 0011 000F 0011 0010 0010 000F 0032 000F 0011 000F 0011 000F 0011 000F 0032 0010 0031 000F 0032 0010 0010 000F 0032 0010 0010 0010 0010 0010 0010 0010 0010 0010 0031 0010 0031 0010 0010 000F 0011 000F 0011 000F 0032 000F 0011 000F 0181",

        # Standby
        "0000 006D 0032 0000 0081 0041 0010 0010 000F 0011 000F 0032 000F 0011 000F 0032 000F 0011 0010 0031 000F 0011 0010 0010 000F 0032 0010 0010 000F 0011 0010 0031 0010 0031 0010 0010 0010 0010 000F 0011 0010 0010 000F 0011 000F 0011 000F 0011 000F 0011 0010 0031 0010 0010 0010 0031 0010 0010 0010 0010 000F 0011 0010 0031 0010 0031 000F 0011 0010 0010 000F 0011 000F 0011 000F 0011 000F 0011 000F 0011 000F 0011 000F 0011 000F 0011 0010 0031 000F 0011 000F 0011 000F 0011 0010 0031 000F 0032 000F 0032 0010 0010 000F 0181",

        # Power On
        "0000 006D 0032 0000 0080 0042 0010 0010 000F 0011 0010 0031 0010 0010 0010 0031 0010 0010 0010 0031 0010 0010 000F 0011 0010 0031 0010 0010 000F 0011 0010 0031 000F 0032 000F 0011 000F 0011 000F 0011 000F 0011 0010 0010 000F 0011 000F 0011 0010 0010 000F 0032 0010 0010 000F 0032 000F 0011 0010 0010 0010 0010 000F 0011 000F 0032 0010 0010 0010 0011 000F 0011 000F 0011 000F 0011 000F 0011 0010 0010 000F 0011 000F 0011 000F 0011 000F 0032 000F 0011 0010 0010 000F 0011 0010 0010 000F 0032 0010 0031 000F 0011 0010 0181",    
    ]

    for code in codes[-1:]:
        full_code_test = ProntoCode(code, Denon_KaseikyoSequence)
        #print(full_code_test.bps1.raw_code)
        cmd, addr, _ = full_code_test.bps1.protocol_decode()
        denon_bsp = Denon_KaseikyoSequence.protocol_encode(cmd, addr)

        # Match
        print(full_code_test.bps1.decode())
        print(denon_bsp.decode())
        
        #Match
        print()
        print(full_code_test.bps1.hex_decode())
        print(denon_bsp.hex_decode())
        

        print()
        x = code
        y = full_code_test.pronto()
        
        # TODO Workout why 00F0 and 000F are present
        print(x)
        print(y)


        z = Denon_KaseikyoPronto.protocol_encode(cmd, addr).pronto()
        aa = Denon_KaseikyoPronto(z)
        bb = Denon_KaseikyoPronto(aa.pronto())
        print(z)

        print(aa.pronto(), "\n\n", bb.pronto())
        print(bb.bps1.decode())
        print("--")


    #print(full_code_test.bps2.hex_decode())
    
    pass