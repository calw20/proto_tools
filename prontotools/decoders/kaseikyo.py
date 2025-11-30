# Denon IR  Decoder

# This is mainly implemented from https://github.dev/Arduino-IRremote/Arduino-IRremote

from typing import Optional
from ..pronto import BurstPair, BurstPairSequence

class KaseikyoBitBurstPair(BurstPair):
    ONE_BURST  = (16, 50)
    ZERO_BURST = (16, 16)
    TOLERANCE  = 0.20

class KaseikyoLeadBurstPair(BurstPair):
    ONE_BURST  = (128, 66)
    ZERO_BURST = (16, 385)
    TOLERANCE  = 0.20
    LEAD_BURST = True

class KaseikyoSequence(BurstPairSequence):
    BIT_BP      = KaseikyoBitBurstPair
    LEAD_IN_BP  = KaseikyoLeadBurstPair
    LEAD_OUT_BP = KaseikyoLeadBurstPair
    KASEIKYO_VENDOR_ID_CODE = 0x0000

    def protocol_decode(self) -> tuple[int, int, int]:
        cmd, address, vendor_code = int(0), int(0), int(0)

        bits = self.decode()
        
        cmd         = int(bits[8:8 + 8], 2)
        address     = int(bits[16:16 + 12], 2)
        vendor_code = int(bits[8+8+12+4:8+8+12+4 + 16], 2)

        return cmd, address, vendor_code

    @classmethod
    def protocol_encode(cls, cmd, address, vendor_code: Optional[int] = None): # pyright: ignore[reportIncompatibleMethodOverride]
        KASEIKYO_VENDOR_BIT_COUNT = 4

        if vendor_code is None:
            vendor_code = cls.KASEIKYO_VENDOR_ID_CODE

        out_bits: str = ""

        tVendorParity = int(f"{vendor_code ^ (vendor_code >> 8):0>8b}"[:8])
        tVendorParity = int(f"{(tVendorParity ^ (tVendorParity >> 4)) & 0xF:0>8b}"[:8])
        
        out_bits += f"{vendor_code:0>16b}"[:16][::-1]
        out_bits += f"{(address << KASEIKYO_VENDOR_BIT_COUNT) | tVendorParity:0>16b}"[:16][::-1]
        out_bits += f"{cmd:0>8b}"[:8][::-1]
        out_bits += f"{cmd ^ int(out_bits[2 * 8: 2 * 8 + 8], 2) ^ int(out_bits[3 * 8: 3 * 8 + 8], 2):0>8b}"[:8][::-1]

        return cls.encode(out_bits[::-1])
    
    def hex_decode(self) -> tuple[str, str, str]:
        cmd, address, vendor_code = self.protocol_decode()
        return hex(cmd), hex(address), hex(vendor_code)