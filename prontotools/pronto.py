# Pronto 
# Based on; https://www.remotecentral.com/features/irdisp1.htm

from collections.abc import Iterable
from typing import Literal, Optional, Type

from math import isclose

# This will give values in BASE10!!
def chunk_code(code: str | Iterable[str] | Iterable[int] | Iterable[BurstPair]) -> tuple[int, ...]:

    # Force code to be an iterable of ints 
    if isinstance(code, str):
        code = code.split()

    # Convert all values into ints
    chunked_code: list[int] = []
    for chunk in code:
        
        if isinstance(chunk, BurstPair):
            on, off = chunk.raw_code
            chunked_code.append(on)
            chunked_code.append(off)
            continue

        elif not isinstance(chunk, int):
            chunk = int(chunk, base=16)
        

        chunked_code.append(chunk)

    return tuple(chunked_code)


class Preamble:
    def __init__(self, code: Optional[str | Iterable[str] | Iterable[int]] = None,
                 carrier_freq_mult: Optional[int] = None, 
                 bps1_len: Optional[int] = None, bps2_len: Optional[int] = None
                 ) -> None:
        
        if code is not None:
            self.__build_preamble(code)
        elif carrier_freq_mult is not None \
            and bps1_len is not None and bps2_len is not None:
            
            self.__raw_code: tuple[int, int, int, int] = (
                    0, carrier_freq_mult, 
                    bps1_len, bps2_len
                )
        else:
            raise ValueError("Incorrect Prams")

    def __build_preamble(self, code: str | Iterable[str] | Iterable[int]):
        self.__raw_code: tuple[int, int, int, int] = chunk_code(code) # pyright: ignore[reportAttributeAccessIssue]
        assert len(self.__raw_code) == 4, "Preamble can only be 4 bytes (4 ints)!"

        if self.__raw_code[0] != 0:
            print(f"Abnormal Code: Preamble starts with {self.start_word:#06x}")

    @staticmethod
    def calc_carrier_freq_mult(carrier_freq: int) -> int:
        freq_mult = 1_000_000 / carrier_freq
        freq_mult /= .241246

        return int(freq_mult)
    
    @staticmethod
    def carrier_freq_from_mult(carrier_freq_multiple: int, in_khz: bool = False) -> int: # Hz
        carrier_freq = 1_000_000 / (carrier_freq_multiple * .241246)
        
        if in_khz:
            carrier_freq /= 1_000

        return int(carrier_freq)

    def __getitem__(self, index) -> int:
        return self.__raw_code[index]

    def __len__(self) -> int:
        return 4

    def __str__(self) -> str:
        out_str = ""
        
        for c in self.__raw_code:
            out_str += f"{c:#06x} "

        return out_str[:-1]

    def __repr__(self) -> str:
        out_str = ""

        out_str +=  "Preamble("
        out_str += f"start_word={self.start_word}"
        out_str += f", carrier_freq={self.carrier_freq}"
        out_str += f", bps1_len={self.bps1_len}"
        out_str += f", bps2_len={self.bps2_len}"
        out_str += f", raw=[{self.__str__()}]"
        out_str += f")"

        return out_str

    @property
    def raw_code(self) -> tuple[int, int, int, int]:
        return self.__raw_code

    @property
    def start_word(self) -> int:
        return self.__raw_code[0]
    
    @property
    def carrier_freq_multiple(self) -> int:
        return self.__raw_code[1]

    def calc_carrier_freq(self, in_khz: bool = False) -> int: # Hz
        return self.carrier_freq_from_mult(self.carrier_freq_multiple, in_khz)

    @property
    def carrier_freq(self) -> int:
        return self.calc_carrier_freq(False)
    
    @property
    def carrier_freq_khz(self) -> int:
        return self.calc_carrier_freq(True)

    @property
    def bps1_len(self) -> int:
        return self.__raw_code[2]
    
    @property
    def bps2_len(self) -> int:
        return self.__raw_code[3]
    
    @property
    def data_len(self) -> int:
        return self.bps1_len + self.bps2_len

class BurstPair:
    ONE_BURST  = (0, 0) # This is Lead-In when lead_burst is True
    ZERO_BURST = (0, 0) # This is Lead-Out when lead_burst is True
    LEAD_BURST = False
    TOLERANCE  = 0.1 # dec percent, default 10%
        
    def __init__(self, 
                 code: Optional[str | Iterable[str] | Iterable[int]] = None, *, 
                 on: Optional[int] = None, off: Optional[int] = None,
                 one_burst:  Optional[tuple[int, int]] = None,
                 zero_burst: Optional[tuple[int, int]] = None,
                 lead_burst: Optional[bool] = None, tolerance: Optional[float] = None 
                 ) -> None:

        if code is not None:
            self.__raw_code: tuple[int, int] = chunk_code(code) # pyright: ignore[reportAttributeAccessIssue]
            assert len(self.__raw_code) == 2, "Burst Pair can only be 2 bytes (2 ints)!"
        elif on is not None and off is not None:
            self.__raw_code: tuple[int, int] = (on, off)
        else:
            raise ValueError("Invalid Arguments!")
        
        self.__tolerance  = tolerance if tolerance else self.TOLERANCE
        self.__lead_burst = lead_burst if lead_burst is not None else self.LEAD_BURST
        self.__one_burst  = one_burst if one_burst else self.ONE_BURST
        self.__zero_burst = zero_burst if zero_burst else self.ZERO_BURST

    @staticmethod
    def isclose(ir_time: float, burst_time: float | Iterable[float], tolerance: float) -> bool:
        if isinstance(burst_time, Iterable):
            p_close = [isclose(ir_time, x, rel_tol=tolerance) for x in burst_time]
            p_close = any(p_close) 
        else:
            p_close = isclose(ir_time, burst_time, rel_tol=tolerance)
        
        return p_close
    
    @staticmethod
    def __decode(ir_time: tuple[float, float], 
                 one_burst : tuple[float | Iterable[float], float | Iterable[float]], 
                 zero_burst: tuple[float | Iterable[float], float | Iterable[float]], 
                 tolerance: float) -> Literal[0, 1] | None:
        on_one   = BurstPair.isclose(ir_time[0], one_burst[0],  tolerance)
        off_one  = BurstPair.isclose(ir_time[1], one_burst[1],  tolerance)
        on_zero  = BurstPair.isclose(ir_time[0], zero_burst[0], tolerance)
        off_zero = BurstPair.isclose(ir_time[1], zero_burst[1], tolerance)

        if on_one and off_one:
            return 1
        elif on_zero and off_zero:
            return 0
        else:
            return None

    @classmethod
    def default_decode(cls, raw_code) -> Literal[0, 1] | None:
        return cls.__decode(raw_code, cls.ONE_BURST, cls.ZERO_BURST, cls.TOLERANCE)    

    def decode(self) -> Literal[0, 1] | None:
        return self.__decode(self.raw_code, self.__one_burst,
                             self.__zero_burst, self.tolerance)
    
    def skip_bit(self) -> bool:
        return self.lead_time

    @classmethod
    def encode(cls, bit: Literal[0, 1]):
        return cls(cls.ONE_BURST if bit else cls.ZERO_BURST)

    @property
    def lead_time(self) -> bool:
        return self.__lead_burst

    @property
    def tolerance(self) -> float:
        return self.__tolerance

    @property
    def raw_code(self) -> tuple[int, int]:
        return self.__raw_code
    
    @property
    def on_time(self) -> int:
        return self.__raw_code[0]
    
    @property
    def off_time(self) -> int:
        return self.__raw_code[1]


    def __getitem__(self, index) -> int:
        return self.__raw_code[index]

    def __str__(self) -> str:
        out_str = ""
        
        for c in self.__raw_code:
            out_str += f"{c:#06x} "

        return out_str[:-1]

    def __repr__(self) -> str:
        out_str = ""

        out_str +=  "BurstPair("
        out_str += f"on_time={self.on_time}"
        out_str += f", off_time={self.off_time}"
        out_str += f", raw=[{self.__str__()}]"
        out_str += f")"

        return out_str

class BurstPairSequence:
    BIT_BP: Type[BurstPair] = BurstPair
    # TODO Make these accept iterables
    LEAD_IN_BP:  Optional[Type[BurstPair]] = None
    LEAD_OUT_BP: Optional[Type[BurstPair]] = None

    @classmethod
    def pair_loader(cls, raw_code) -> list[BurstPair]:
        pairs: list[BurstPair] = []
        
        for i in range(0, len(raw_code), 2):
            if i == 0 and cls.LEAD_IN_BP is not None:
                pair = cls.LEAD_IN_BP(
                            on  = raw_code[i], 
                            off = raw_code[i+1]
                        )
            else:
                pair = cls.BIT_BP(
                            on  = raw_code[i], 
                            off = raw_code[i+1]
                        )
            
            pairs.append(pair)


        if cls.LEAD_OUT_BP is not None:
           pairs[-1] = cls.LEAD_OUT_BP(
                            on  = raw_code[-2], 
                            off = raw_code[-1]
                        )
        
        return pairs


    def __init__(self, code: str | Iterable[str] | Iterable[int] | Iterable[BurstPair]) -> None:
        self.__raw_code: tuple[int, ...] = chunk_code(code)
        assert len(self.__raw_code) % 2 == 0, "Must have an even number of Bytes!"

        self.__pairs: list[BurstPair] = []

        if len(self.__raw_code) <= 0: 
            return

        self.__pairs = self.pair_loader(self.__raw_code)

    def decode(self) -> str:
        out_str = ""
        
        for p in self.pairs:
            if not p.skip_bit(): # Ignore lead in/out bursts
                out_str += f"{p.decode()}"

        return out_str[::-1]

    def protocol_decode(self) -> ...:
        raise NotImplementedError

    @classmethod
    def encode(cls, bits_in: str | Iterable[int]):
        data: list[BurstPair] = []

        data_in: list[Literal[0, 1]] = []
        if isinstance(bits_in, str):
            for c in bits_in:
                if c == " ": continue
                assert c == "0" or c == "1", "String can only contain 0, 1 or space (` `)"
                data_in.append(int(c)) # pyright: ignore[reportArgumentType]
        else:
            for c in bits_in:
                assert c == 0 or c == 1, "Iterable[int] can only contain 0 or 1"
                data_in.append(c) # pyright: ignore[reportArgumentType]

        # Build the list (its reversed)
        if cls.LEAD_OUT_BP is not None:
            data.append(cls.LEAD_OUT_BP.encode(0))

        for bit in data_in:
            data.append(cls.BIT_BP.encode(bit))

        if cls.LEAD_IN_BP is not None:
            data.append(cls.LEAD_IN_BP.encode(1))
        
        data = data[::-1]

        return cls(data)

    @classmethod
    def protocol_encode(cls, *args, **kwargs):
        raise NotImplementedError

    def __getitem__(self, index) -> int:
        return self.__raw_code[index]

    def __len__(self) -> int:
        return len(self.pairs)

    def __str__(self) -> str:
        out_str = ""
        
        for c in self.__raw_code:
            out_str += f"{c:#06x} "

        return out_str[:-1]

    def __repr__(self) -> str:
        out_str = ""

        out_str +=  "BurstPairSequence("
        out_str += f"len={self.__len__()}"
        
        out_str +=  ", pairs=("
        for pair in self.pairs:
            out_str += f"{pair.__repr__()}, "
        out_str = out_str[:-2]    
        
        out_str +=  ")"        
        out_str += f", raw=[{self.__str__()}]"
        out_str += f")"

        return out_str
    
    @property
    def raw_code(self) -> tuple[int, ...]:
        return self.__raw_code
    
    @property
    def pairs(self) -> tuple[BurstPair, ...]:
        return tuple(self.__pairs)

# TODO Refactor to allow encoding
class ProntoCode:
    BP_SEQ: Type[BurstPairSequence] = BurstPairSequence
    CARRIER_FREQ_MULT: Optional[int] = None

    def __init__(self, code: str | Iterable[str] | Iterable[int] | None = None,
                 bp_sequence: Optional[Type[BurstPairSequence]] = None, *,
                 
                 carrier_freq_mult: Optional[int] = None, 
                 bps1: Optional[BurstPairSequence] = None, 
                 bps2: Optional[BurstPairSequence] = None
                 ) -> None:

        self.__bp_seq = bp_sequence if bp_sequence else self.BP_SEQ

        if code is not None:
            self.__raw_code: tuple[int, ...] = chunk_code(code)
            assert len(self.__raw_code) >= 4 and len(self.__raw_code) % 2 == 0, "Code must be longer then the preamble and a multiple of 2!"

            self.__preamble = Preamble(self.__raw_code[:4])

            pre_offset  = len(self.__preamble) 
            bps1_offset = pre_offset + self.__preamble.bps1_len * 2
            bps2_offset = bps1_offset + self.__preamble.bps2_len * 2

            self.__bps1 = self.__bp_seq(self.__raw_code[pre_offset:bps1_offset])
            self.__bps2 = self.__bp_seq(self.__raw_code[bps1_offset:bps2_offset])

            assert len(self.__preamble) + len(self.__bps1)*2 + len(self.__bps2)*2 == len(self.__raw_code), f"Must have same shape!! {len(self.__preamble)} + {len(self.__bps1)}*2 + {len(self.__bps2)}*2 != {len(self.__raw_code)}"
        
        elif carrier_freq_mult or bps1 or bps2:
            carrier_freq_mult = carrier_freq_mult if carrier_freq_mult else self.CARRIER_FREQ_MULT

            if carrier_freq_mult is None:
                raise ValueError("Missing Carrier Freq")

            bps1 = bps1 if bps1 else self.__bp_seq([])
            bps2 = bps2 if bps2 else self.__bp_seq([])
            
            self.__preamble = Preamble(
                carrier_freq_mult = carrier_freq_mult,
                bps1_len = len(bps1),
                bps2_len = len(bps2)
            )

            pre_offset  = len(self.__preamble) 
            bps1_offset = pre_offset + self.__preamble.bps1_len * 2
            bps2_offset = bps1_offset + self.__preamble.bps2_len * 2
    
            self.__bps1 = bps1
            self.__bps2 = bps2

            self.__raw_code = self.__preamble.raw_code + \
                                self.bps1.raw_code + self.bps2.raw_code

    @classmethod
    def protocol_encode(cls, *args, **kwargs):
        raise NotImplementedError
     

    def pronto(self) -> str:
        out_str = ""

        for c in self.raw_code:
            out_str += f"{c:0>4X}" + " "#[2:2 + 2] + f"{c:0>4X}"[:2] + " "

        return out_str[:-1]

    def __getitem__(self, index) -> int:
        return self.__raw_code[index]
    
    def __str__(self) -> str:
        out_str = ""
        
        for c in self.__raw_code:
            out_str += f"{c:#06x} "

        return out_str[:-1]
    
    def __repr__(self) -> str:
        out_str = ""

        out_str +=  "ProntoCode("
        out_str += f"Preamble={self.preamble.__repr__()}"
        out_str += f", BurstPairSequence_1={self.bps1.__repr__()}"
        out_str += f", BurstPairSequence_2={self.bps2.__repr__()}"
        out_str += f", raw=[{self.__str__()}]"
        out_str += f")"

        return out_str
    
    @property
    def raw_code(self) -> tuple[int, ...]:
        return self.__raw_code
    
    # Preamble & Data
    @property
    def preamble(self) -> Preamble:
        return self.__preamble

    @property
    def bps1(self) -> BurstPairSequence:
        return self.__bps1

    @property
    def bps2(self) -> BurstPairSequence:
        return self.__bps2


    # Preamble Data
    @property
    def carrier_freq_mult(self) -> int:
        return self.preamble.carrier_freq_multiple
    
    @property
    def carrier_freq(self) -> int:
        return self.preamble.calc_carrier_freq(False)
    
    @property
    def carrier_freq_khz(self) -> int:
        return self.preamble.calc_carrier_freq(True)
    
    @property
    def bps1_len(self) -> int:
        return self.preamble.bps1_len
    
    @property
    def bps2_len(self) -> int:
        return self.preamble.bps2_len



if __name__ == "__main__":
    # Sony Power On Code
    code1 = "0000 0067 0000 0015 0060 0018 0018 0018 0030 0018 0030 0018 0030 0018 0018 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 0018 0030 0018 0030 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 03f6"
    
    preamble_test = Preamble(chunk_code(code1)[:4])
    print(preamble_test.carrier_freq)
    print(preamble_test.carrier_freq_khz)
    
    burstpair_test = BurstPair(chunk_code(code1)[4:6])
    print(burstpair_test)
    
    bp_seq_test = BurstPairSequence(chunk_code(code1)[4:])
    print(bp_seq_test)

    full_code_test = ProntoCode(code1)
    print(full_code_test)
    pass
