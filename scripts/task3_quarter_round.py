"""
Task 3: ChaCha20 Quarter-Round Implementation
CSCI/CSCY 4407 - Assignment 1
"""

MASK32 = 0xFFFFFFFF


def rotl32(v: int, n: int) -> int:
    """Left-rotate 32-bit word v by n bits."""
    v &= MASK32
    return ((v << n) | (v >> (32 - n))) & MASK32


def quarter_round(a: int, b: int, c: int, d: int):
    """
    ChaCha20 quarter-round function.
    Operates on four 32-bit words and returns the updated (a, b, c, d).

    Operations:
        a += b; d ^= a; d <<<= 16
        c += d; b ^= c; b <<<= 12
        a += b; d ^= a; d <<<= 8
        c += d; b ^= c; b <<<= 7
    """
    # Block 1
    a = (a + b) & MASK32
    d ^= a
    d = rotl32(d, 16)

    # Block 2
    c = (c + d) & MASK32
    b ^= c
    b = rotl32(b, 12)

    # Block 3
    a = (a + b) & MASK32
    d ^= a
    d = rotl32(d, 8)

    # Block 4
    c = (c + d) & MASK32
    b ^= c
    b = rotl32(b, 7)

    return a, b, c, d


def quarter_round_verbose(a: int, b: int, c: int, d: int):
    """Same as quarter_round but prints every intermediate step."""
    print(f"  Input:  a=0x{a:08x}  b=0x{b:08x}  c=0x{c:08x}  d=0x{d:08x}")

    # Block 1
    a = (a + b) & MASK32
    print(f"  [B1] a += b       -> a=0x{a:08x}")
    d ^= a
    print(f"  [B1] d ^= a       -> d=0x{d:08x}")
    d = rotl32(d, 16)
    print(f"  [B1] d <<<= 16    -> d=0x{d:08x}")

    # Block 2
    c = (c + d) & MASK32
    print(f"  [B2] c += d       -> c=0x{c:08x}")
    b ^= c
    print(f"  [B2] b ^= c       -> b=0x{b:08x}")
    b = rotl32(b, 12)
    print(f"  [B2] b <<<= 12    -> b=0x{b:08x}")

    # Block 3
    a = (a + b) & MASK32
    print(f"  [B3] a += b       -> a=0x{a:08x}")
    d ^= a
    print(f"  [B3] d ^= a       -> d=0x{d:08x}")
    d = rotl32(d, 8)
    print(f"  [B3] d <<<= 8     -> d=0x{d:08x}")

    # Block 4
    c = (c + d) & MASK32
    print(f"  [B4] c += d       -> c=0x{c:08x}")
    b ^= c
    print(f"  [B4] b ^= c       -> b=0x{b:08x}")
    b = rotl32(b, 7)
    print(f"  [B4] b <<<= 7     -> b=0x{b:08x}")

    print(f"  Output: a=0x{a:08x}  b=0x{b:08x}  c=0x{c:08x}  d=0x{d:08x}")
    return a, b, c, d


if __name__ == "__main__":
    # Task 2 / Task 3 input values
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    print("=== Task 3: ChaCha20 Quarter-Round ===")
    print(f"Input values:")
    print(f"  a = 0x{a:08x}")
    print(f"  b = 0x{b:08x}")
    print(f"  c = 0x{c:08x}")
    print(f"  d = 0x{d:08x}")
    print()

    print("Step-by-step execution:")
    a_out, b_out, c_out, d_out = quarter_round_verbose(a, b, c, d)

    print()
    print("Final outputs:")
    print(f"  a = 0x{a_out:08x}")
    print(f"  b = 0x{b_out:08x}")
    print(f"  c = 0x{c_out:08x}")
    print(f"  d = 0x{d_out:08x}")
