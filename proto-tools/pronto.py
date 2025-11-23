# Pronto 
# Based on; https://www.remotecentral.com/features/irdisp1.htm

from collections.abc import Iterable

# This will give values in BASE10!!
def chunk_code(code: str | Iterable[str] | Iterable[int]) -> tuple[int, ...]:

    # Force code to be an iterable of ints 
    if isinstance(code, str):
        code = code.split()

    # Convert all values into ints
    chunked_code: list[int] = []
    for chunk in code:
        if not isinstance(chunk, int):
            chunk = int(chunk, base=16)

        chunked_code.append(chunk)

    return tuple(chunked_code)

    

class ProntoCode:
    def __init__(self, code: str | Iterable[str] | Iterable[int]) -> None:
        pass

class Preamble:
    def __init__(self, code: str | Iterable[str] | Iterable[int]) -> None:
        self._raw_code: tuple[int, int, int, int] = chunk_code(code) # pyright: ignore[reportAttributeAccessIssue]
        assert len(self._raw_code) == 4, "Preamble can only be 4 bytes!"

        if self._raw_code[0] != 0:
            print(f"Abnormal Code: Preamble starts with {self.start_word:#06x}")
    
    def __getitem__(self, index) -> int:
        return self._raw_code[index]

    def __str__(self) -> str:
        out_str = ""
        
        for c in self._raw_code:
            out_str += f"{c:#06x} "

        return out_str[:-1]

    def __repr__(self) -> str:
        out_str = ""

        out_str +=  "Preamble("
        out_str += f"start_word={self.start_word:#06x}"
        out_str += f", carrier_freq={self.carrier_freq:#06x}"
        out_str += f", bps1_len={self.bps1_len:#06x}"
        out_str += f", bps2_len={self.bps2_len:#06x}"
        out_str += f", raw=[{self.__str__()}]"
        out_str += f")"

        return out_str

    @property
    def raw_code(self) -> tuple[int, int, int, int]:
        return self._raw_code

    @property
    def start_word(self) -> int:
        return self._raw_code[0]
    
    @property
    def carrier_freq(self) -> int:
        return self._raw_code[1]
    
    @property
    def bps1_len(self) -> int:
        return self._raw_code[2]
    
    @property
    def bps2_len(self) -> int:
        return self._raw_code[3]

class ProntoBurstPair:
    def __init__(self, code: str | Iterable[str] | Iterable[int]) -> None:
        self._raw_code: tuple[int, int] = chunk_code(code) # pyright: ignore[reportAttributeAccessIssue]
        assert len(self._raw_code) == 2, "Burst Pair can only be 4 bytes!"

    def __getitem__(self, index) -> int:
        return self._raw_code[index]

    def __str__(self) -> str:
        out_str = ""
        
        for c in self._raw_code:
            out_str += f"{c:#06x} "

        return out_str[:-1]

    def __repr__(self) -> str:
        out_str = ""

        out_str +=  "Preamble("
        out_str += f"on_time={self.on_time:#06x}"
        out_str += f", off_time={self.off_time:#06x}"
        out_str += f", raw=[{self.__str__()}]"
        out_str += f")"

        return out_str
    
    @property
    def raw_code(self) -> tuple[int, int]:
        return self._raw_code
    
    @property
    def on_time(self) -> int:
        return self._raw_code[0]
    
    @property
    def off_time(self) -> int:
        return self._raw_code[1]

class BurstPairSequence:
    pass


if __name__ == "__main__":
    code1 = "0000 0067 0000 0015 0060 0018 0018 0018 0030 0018 0030 0018 0030 0018 0018 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 0018 0030 0018 0030 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 0018 0018 0018 0030 0018 0018 03f6"
    
    foo = Preamble(chunk_code(code1)[:4])
    print(foo)
