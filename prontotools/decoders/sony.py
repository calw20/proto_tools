from ..pronto import BurstPair, BurstPairSequence, ProntoCode

class SonyBitBurstPair(BurstPair):
    ONE_BURST  = (48, 24)
    ZERO_BURST = (24, 24)

class SonyLeadBurstPair(BurstPair):
    ONE_BURST  = (96, 24)
    ZERO_BURST = ([24, 48], 1024)
    LEAD_BURST = True

    def skip_bit(self) -> bool:
        return bool(self.decode()) # Only skip the first bit

class SonySequence(BurstPairSequence):
    BIT_BP      = SonyBitBurstPair
    LEAD_IN_BP  = SonyLeadBurstPair
    LEAD_OUT_BP = SonyLeadBurstPair

    # Code, Device ID
    def protocol_decode(self) -> tuple[int, int]:
        data = self.decode()
        key_code = data[-7:]
        device_id = data[:-7]

        return int(key_code, base=2), int(device_id, base=2)
    
    #TODO Fix this
    # @classmethod
    # def protocol_encode(cls, key_code: int, device_id: int, did_bits: Optional[int] = None):
    #     key_code_s  = bin(key_code)[2:]
    #     device_id_s = bin(device_id)[2:]

    #     if did_bits is not None:
    #         device_id_s = device_id_s[:did_bits]
        
    #     data = f"{device_id_s}{key_code_s}"

    #     return cls.encode(data)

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