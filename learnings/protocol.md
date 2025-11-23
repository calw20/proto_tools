# Main Info from
- [https://www.remotecentral.com/features/irdisp1.htm](https://www.remotecentral.com/features/irdisp1.htm)
- [https://www.etcwiki.org/wiki/Pronto_Infrared_Format](https://www.etcwiki.org/wiki/Pronto_Infrared_Format)

# The Protocol
- 3 Parts
Preamble + Busrt Pair Sequance 1 + Busrt Pair Sequance 2

Can be in any order; Pre + BPS 1 + BPS 2 // Pre + BPS 1 // Pre + BPS 2

-- Always written as *pairs* of hex codes

## The Preamble
4 hex numbers; NOT pairs 

> 2 Bytes per number (16 bits)

1. 0x0000: Always (0) for learned codes
2. 0xaaaa: Int Frequancy Multiplyer -- Carrier Freq (kHz) = 1000000/(N * .241246)
   - Example: N = 103 (0x67)
   - Freq = 1000000 / (103 * .241246) = 40,244
   - Roughly 40,000 (within 10% tol) 
3. 0xbbbb: Number of burst pairs for BPS 1
4. 0xcccc: Number of burst pairs for BPS 2

## The Data
5. Burst Pair 1 or 2 Start
   - If BPS 1 Count (3.) is 0x0000 (0) then it jumps right to BPS 2
   - No seperator either, once N count is up it rolls over to BPS N+1


Often IR bursts will have a;
1. Lead-in Burst Pair
2. Data Pair/s
3. Lead-out Burst Pair
    - This often has a longer off-time to help avoid collisions

BPS 1 is generally only sent on button press, whilst BPS2 is sent WHILST the key is held down.

# Encoding Notes

> Most encoding is LSB


