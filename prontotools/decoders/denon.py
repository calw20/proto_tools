# Denon IR Protocol Decoder

from typing import Any, Iterable, Optional
from ..pronto import BurstPair, BurstPairSequence, ProntoCode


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
class Denon2BitBurstPair(BurstPair):
    ONE_BURST  = (16, 50)
    ZERO_BURST = (16, 16)
    TOLERANCE  = 0.20

class Denon2LeadBurstPair(BurstPair):
    ONE_BURST  = (128, 66)
    ZERO_BURST = (16, 385)
    TOLERANCE  = 0.20
    LEAD_BURST = True

# This is implemented from https://github.dev/Arduino-IRremote/Arduino-IRremote
class Denon2Sequence(BurstPairSequence):
    BIT_BP      = Denon2BitBurstPair
    LEAD_IN_BP  = Denon2LeadBurstPair
    LEAD_OUT_BP = Denon2LeadBurstPair
    KASEIKYO_VENDOR_ID_CODE = 0x3254

    def protocol_decode(self, ret_hex: bool=False) -> tuple[int, int, int]:
        cmd, address, vendor_code = int(0), int(0), int(0)

        bits = self.decode()
        
        cmd         = int(bits[8:8 + 8], 2)
        address     = int(bits[16:16 + 12], 2)
        vendor_code = int(bits[8+8+12+4:8+8+12+4 + 16], 2)

        if not ret_hex:
            return cmd, address, vendor_code
        else:
            return hex(cmd), hex(address), hex(vendor_code)


    @classmethod
    def protocol_encode(cls, cmd, address, vendor_code: Optional[int] = None):
        if vendor_code is None:
            vendor_code = cls.KASEIKYO_VENDOR_ID_CODE

        out_bits: str = ""

        tVendorParity = int(f"{vendor_code ^ (vendor_code >> 8):0>8b}"[:8])
        tVendorParity = int(f"{(tVendorParity ^ (tVendorParity >> 4)) & 0xF:0>8b}"[:8])
        
        out_bits += f"{vendor_code:0>16b}"[:16][::-1]
        out_bits += f"{(address << 4) | tVendorParity:0>16b}"[:16][::-1]
        out_bits += f"{cmd:0>8b}"[:8][::-1]
        out_bits += f"{cmd ^ int(out_bits[2 * 8: 2 * 8 + 8], 2) ^ int(out_bits[3 * 8: 3 * 8 + 8], 2):0>8b}"[:8][::-1]

        return cls.encode(out_bits[::-1])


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

    for code in codes:
        full_code_test = ProntoCode(code, Denon2Sequence)
        #print(full_code_test.bps1.raw_code)
        print(full_code_test.bps1.decode())
        cmd, addr, _ = full_code_test.bps1.protocol_decode()
        print(Denon2Sequence.protocol_encode(cmd, addr).decode())
        print()
        print(full_code_test.bps1.protocol_decode(True))
        print(Denon2Sequence.protocol_encode(cmd, addr).protocol_decode(True))
        print("--")


    #print(full_code_test.bps2.hex_decode())
    
    pass