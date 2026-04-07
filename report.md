# CSCI/CSCY 4407: Assignment 1
## ChaCha20 Quarter-Round Function Analysis & Implementation

**Name:** Matthew Kenner
**Course:** CSCI/CSCY 4407: Security & Cryptography
**Instructor:** Dr. Victor Kebande | **TA:** Celest Kester
**Semester:** Spring 2026

---

## Task 1: Understanding the Operations

### Addition Modulo 2³²

Addition modulo 2³² treats two 32-bit integers as unsigned values, sums them, and discards any carry out of bit 31. This means the result always stays within the 32-bit range [0, 2³² − 1], naturally wrapping around when the true sum exceeds 2³². For example, 0xFFFFFFFF + 0x00000001 = 0x00000000 (mod 2³²).

In cryptographic designs, modular addition is valuable because it introduces **non-linearity through carry propagation**. A single bit change in either operand can cascade carries through many higher-order bits, causing widespread changes in the result. This carry-chain behavior is difficult to predict linearly, which makes it effective at mixing bits. It is also extremely fast on modern hardware since it maps directly to a single machine instruction.

### XOR Operation

The XOR (exclusive-OR) operation compares two bits and outputs 1 if they differ and 0 if they are the same. Applied to 32-bit words, it operates on every bit position independently. A key property is that it is its own inverse: `x XOR y XOR y = x`, meaning it can be undone by XORing again with the same value, which is essential for invertible cipher designs.

In cryptography, XOR is used to combine two data streams (such as a key stream and plaintext) without introducing a directional bias. Because XOR has no carry propagation, it is **linear** and does not contribute non-linearity on its own. However, it complements modular addition precisely because of this: alternating XOR and addition creates a layer structure where the weaknesses of one are offset by the other, together producing strong bit mixing.

### Bit Rotation (Left Rotation)

A left rotation by n bits (`<<<n`) shifts all bits of a 32-bit word n positions toward the most significant bit, and the n bits that "fall off" the top are reinserted at the bottom. Unlike a logical left shift, no bits are discarded. For example, rotating 0x80000000 left by 1 gives 0x00000001.

Bit rotation is significant in cryptographic design because it **repositions bits across the word** without any information loss. After a rotation, bits that were in high positions are now in low positions (or vice versa), meaning that subsequent additions and XOR operations will interact with those bits at new alignments. This ensures that the influence of any input bit is spread across many positions over successive operations.

### Why These Three Together?

ChaCha belongs to the ARX (Addition–Rotation–XOR) family of ciphers. These three operations are chosen together because they balance each other's limitations:

- **Modular addition** provides non-linearity through carry propagation, but it alone is asymmetric (low bits affect high bits via carries, but not the reverse).
- **XOR** is fast and lossless but entirely linear, so it cannot create non-linearity by itself.
- **Bit rotation** moves bits into different positions so that the next addition or XOR operates on different alignments, spreading influence bidirectionally across the word.

Together they achieve both **confusion** (making the relationship between key/input and output complex) and **diffusion** (spreading the influence of each input bit widely) without requiring lookup tables (S-boxes). This makes ChaCha efficient on virtually all hardware, including embedded processors and environments where cache-timing attacks on table lookups are a concern.

---

## Task 2: Manual Quarter-Round Computation

**Input values:**
- a = 0x11111111
- b = 0x01020304
- c = 0x9b8d6f43
- d = 0x01234567

### Block 1: `a += b; d ^= a; d <<<= 16`

**Step 1: a = a + b (mod 2³²):**
```
  0x11111111
+ 0x01020304
= 0x12131415   (sum = 303,240,213; no overflow)
```

**Step 2: d = d XOR a:**
```
  0x01234567   (d)
  0x12131415   (a)
  ----------
  0x13305172   (XOR nibble by nibble: 0^1=1, 1^2=3, 2^1=3, 3^3=0, 4^1=5, 5^4=1, 6^1=7, 7^5=2)
```

**Step 3: d = d <<< 16 (rotate left 16 bits, swap upper and lower 16-bit halves):**
```
  0x13305172  →  upper 16: 0x1330, lower 16: 0x5172
  Result: 0x51721330
```

| Step | Operation | Result |
|------|-----------|--------|
| 1 | a = 0x11111111 + 0x01020304 (mod 2³²) | a = **0x12131415** |
| 2 | d = 0x01234567 XOR 0x12131415 | d = **0x13305172** |
| 3 | d = 0x13305172 <<< 16 | d = **0x51721330** |

---

### Block 2: `c += d; b ^= c; b <<<= 12`

**Step 4: c = c + d (mod 2³²):**
```
  0x9b8d6f43
+ 0x51721330
= 0xecff8273   (sum = 3,976,124,019; no overflow)
```

**Step 5: b = b XOR c:**
```
  0x01020304   (b)
  0xecff8273   (c)
  ----------
  0xedfd8177   (XOR: 0^e=e, 1^c=d, 0^f=f, 2^f=d, 0^8=8, 3^2=1, 0^7=7, 4^3=7)
```

**Step 6: b = b <<< 12:**
```
  0xedfd8177
  Binary: 1110 1101 1111 1101 1000 0001 0111 0111
  Top 12 bits (31..20): 1110 1101 1111  = 0xEDF
  Bottom 20 bits (19..0): 1101 1000 0001 0111 0111  = 0xD8177
  Rotated: 0xD8177EDF
```

| Step | Operation | Result |
|------|-----------|--------|
| 4 | c = 0x9b8d6f43 + 0x51721330 (mod 2³²) | c = **0xecff8273** |
| 5 | b = 0x01020304 XOR 0xecff8273 | b = **0xedfd8177** |
| 6 | b = 0xedfd8177 <<< 12 | b = **0xd8177edf** |

---

### Block 3: `a += b; d ^= a; d <<<= 8`

**Step 7: a = a + b (mod 2³²):**
```
  0x12131415
+ 0xd8177edf
= 0xea2a92f4   (sum = 3,928,404,724; no overflow)
```

**Step 8: d = d XOR a:**
```
  0x51721330   (d)
  0xea2a92f4   (a)
  ----------
  0xbb5881c4   (XOR: 5^e=b, 1^a=b, 7^2=5, 2^a=8, 1^9=8, 3^2=1, 3^f=c, 0^4=4)
```

**Step 9: d = d <<< 8:**
```
  0xbb5881c4
  Top 8 bits: 0xBB   →   go to bottom
  Bottom 24 bits: 0x5881C4   →   shift to top
  Result: 0x5881c4bb
```

| Step | Operation | Result |
|------|-----------|--------|
| 7 | a = 0x12131415 + 0xd8177edf (mod 2³²) | a = **0xea2a92f4** |
| 8 | d = 0x51721330 XOR 0xea2a92f4 | d = **0xbb5881c4** |
| 9 | d = 0xbb5881c4 <<< 8 | d = **0x5881c4bb** |

---

### Block 4: `c += d; b ^= c; b <<<= 7`

**Step 10: c = c + d (mod 2³²):**
```
  0xecff8273
+ 0x5881c4bb
= 0x14581472e → mod 2³² = 0x4581472e   (overflow: subtract 2³²)
```

**Step 11: b = b XOR c:**
```
  0xd8177edf   (b)
  0x4581472e   (c)
  ----------
  0x9d9639f1   (XOR: d^4=9, 8^5=d, 1^8=9, 7^1=6, 7^4=3, e^7=9, d^2=f, f^e=1)
```

**Step 12: b = b <<< 7:**
```
  0x9d9639f1
  Binary: 1001 1101 1001 0110 0011 1001 1111 0001
  Top 7 bits (31..25): 100 1110 = 0x4E
  Bottom 25 bits (24..0): 1 1001 0110 0011 1001 1111 0001
  Rotated: 1100 1011 0001 1100 1111 1000 1100 1110 = 0xcb1cf8ce
```

| Step | Operation | Result |
|------|-----------|--------|
| 10 | c = 0xecff8273 + 0x5881c4bb (mod 2³²) | c = **0x4581472e** |
| 11 | b = 0xd8177edf XOR 0x4581472e | b = **0x9d9639f1** |
| 12 | b = 0x9d9639f1 <<< 7 | b = **0xcb1cf8ce** |

---

**Final output values:**
- a = 0xea2a92f4
- b = 0xcb1cf8ce
- c = 0x4581472e
- d = 0x5881c4bb

---

## Task 3: Implementation of the Quarter-Round

**Source code:** `scripts/task3_quarter_round.py`

```python
"""
Task 3: ChaCha20 Quarter-Round Implementation
CSCI/CSCY 4407 - Assignment 1
"""

MASK32 = 0xFFFFFFFF


def rotl32(v: int, n: int) -> int:
    """Left-rotate 32-bit word v by n bits.

    Shifts v left by n positions; bits that overflow the 32-bit boundary
    wrap around and re-enter from the right. The MASK32 ensures the result
    stays within 32 bits.
    """
    v &= MASK32
    return ((v << n) | (v >> (32 - n))) & MASK32


def quarter_round(a: int, b: int, c: int, d: int):
    """
    ChaCha20 quarter-round function.
    Operates on four 32-bit words and returns the updated (a, b, c, d).

    Operations (from Bernstein 2008):
        a += b; d ^= a; d <<<= 16   (Block 1)
        c += d; b ^= c; b <<<= 12   (Block 2)
        a += b; d ^= a; d <<<= 8    (Block 3)
        c += d; b ^= c; b <<<= 7    (Block 4)

    Each block performs one modular addition, one XOR, and one rotation.
    All additions are mod 2^32 (enforced by MASK32).
    """
    # Block 1: mix a and b into d, then rotate d
    a = (a + b) & MASK32   # modular addition: mixes a and b
    d ^= a                  # XOR: spreads a's value into d
    d = rotl32(d, 16)       # rotation: repositions d's bits

    # Block 2: mix c and d into b, then rotate b
    c = (c + d) & MASK32   # modular addition: mixes c and d
    b ^= c                  # XOR: spreads c's value into b
    b = rotl32(b, 12)       # rotation: repositions b's bits

    # Block 3: mix a and b into d again (second pass), then rotate d
    a = (a + b) & MASK32   # modular addition: updates a with modified b
    d ^= a                  # XOR: spreads updated a into d
    d = rotl32(d, 8)        # rotation: repositions d's bits

    # Block 4: mix c and d into b again (second pass), then rotate b
    c = (c + d) & MASK32   # modular addition: updates c with modified d
    b ^= c                  # XOR: spreads updated c into b
    b = rotl32(b, 7)        # rotation: final repositioning of b's bits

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
    # Task 2 / Task 3 input values from the assignment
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
```

**Program output:**

```
=== Task 3: ChaCha20 Quarter-Round ===
Input values:
  a = 0x11111111
  b = 0x01020304
  c = 0x9b8d6f43
  d = 0x01234567

Step-by-step execution:
  Input:  a=0x11111111  b=0x01020304  c=0x9b8d6f43  d=0x01234567
  [B1] a += b       -> a=0x12131415
  [B1] d ^= a       -> d=0x13305172
  [B1] d <<<= 16    -> d=0x51721330
  [B2] c += d       -> c=0xecff8273
  [B2] b ^= c       -> b=0xedfd8177
  [B2] b <<<= 12    -> b=0xd8177edf
  [B3] a += b       -> a=0xea2a92f4
  [B3] d ^= a       -> d=0xbb5881c4
  [B3] d <<<= 8     -> d=0x5881c4bb
  [B4] c += d       -> c=0x4581472e
  [B4] b ^= c       -> b=0x9d9639f1
  [B4] b <<<= 7     -> b=0xcb1cf8ce
  Output: a=0xea2a92f4  b=0xcb1cf8ce  c=0x4581472e  d=0x5881c4bb

Final outputs:
  a = 0xea2a92f4
  b = 0xcb1cf8ce
  c = 0x4581472e
  d = 0x5881c4bb
```

![alt text](task3.png)

**Explanation of each step:**

The `MASK32 = 0xFFFFFFFF` constant ensures that Python's arbitrary-precision integers are truncated to 32 bits after every addition (via bitwise AND), replicating C-style unsigned 32-bit overflow. The `rotl32` function implements left rotation by shifting the value left by n bits, shifting a copy right by (32 - n) bits to capture the wrapped-around portion, and ORing the two together.

In Block 1, `a += b` mixes a and b via modular addition, then the result XORs into d (spreading the a+b carry effects into d), followed by a 16-bit rotation of d which repositions all bits of d. Block 2 then uses the modified d to update c, and c's new value XORs into b with a 12-bit rotation. Block 3 repeats the pattern for a using the modified b, and Block 4 completes the cycle by updating c again and applying a final 7-bit rotation to b. Each block feeds its output into the next, so by the end all four words have mutually influenced each other.

The program output matches the manual computation in Task 2 exactly, confirming the implementation is correct.

---

## Task 4: Diffusion Experiment

**Source code:** `scripts/task4_diffusion.py`

```python
"""
Task 4: Diffusion Experiment
Flip one bit in input word 'a' and compare outputs.
CSCI/CSCY 4407 - Assignment 1
"""

from task3_quarter_round import quarter_round


def count_differing_bits(x: int, y: int) -> int:
    """Count the number of bit positions that differ between two 32-bit words."""
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    """Sum differing bits across all four output words."""
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


if __name__ == "__main__":
    # Original inputs (Task 2 values)
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    # Run original
    orig_out = quarter_round(a, b, c, d)

    # Flip bit 0 (LSB) of a
    BIT_POS = 0
    a_flipped = a ^ (1 << BIT_POS)
    mod_out = quarter_round(a_flipped, b, c, d)

    print("=== Task 4: Diffusion Experiment ===")
    print(f"Original a = 0x{a:08x}")
    print(f"Flipped  a = 0x{a_flipped:08x}  (bit {BIT_POS} flipped)")
    print()

    labels = ['a', 'b', 'c', 'd']
    print(f"{'Word':<6} {'Original':>12} {'Modified':>12} {'Bits Changed':>14}")
    print("-" * 48)
    for label, o, m in zip(labels, orig_out, mod_out):
        diff = count_differing_bits(o, m)
        print(f"  {label}    0x{o:08x}   0x{m:08x}   {diff:>6} / 32")

    total = total_bit_diff(orig_out, mod_out)
    print("-" * 48)
    print(f"  Total bits changed: {total} / 128")
    print()
    print("Observation:")
    print(f"  Flipping 1 input bit changed {total} output bits across all 4 words.")

```

**Setup:** Flip bit 0 (LSB) of input word `a`. Original a = 0x11111111 → Modified a = 0x11111110.

**Results:**

| Word | Original Output | Modified Output | Bits Changed |
|------|----------------|----------------|--------------|
| a | 0xea2a92f4 | 0x3a2a92d4 | 4 / 32 |
| b | 0xcb1cf8ce | 0x4a8c0f37 | 17 / 32 |
| c | 0x4581472e | 0x468266de | 10 / 32 |
| d | 0x5881c4bb | 0x5981e46b | 5 / 32 |
| **Total** | | | **36 / 128** |

```
=== Task 4: Diffusion Experiment ===
Original a = 0x11111111
Flipped  a = 0x11111110  (bit 0 flipped)

Word       Original     Modified   Bits Changed
------------------------------------------------
  a    0xea2a92f4   0x3a2a92d4        4 / 32
  b    0xcb1cf8ce   0x4a8c0f37       17 / 32
  c    0x4581472e   0x468266de       10 / 32
  d    0x5881c4bb   0x5981e46b        5 / 32
------------------------------------------------
  Total bits changed: 36 / 128

Observation:
  Flipping 1 input bit changed 36 output bits across all 4 words.
```

![alt text](task4.png)

**Analysis:**

Flipping a single input bit (bit 0 of `a`) caused 36 out of 128 output bits to change — that is, 28% of all output bits were affected by one input bit. Crucially, the change propagated into **all four** output words, not just `a`. This demonstrates the cross-word diffusion of the quarter-round: the initial change in `a` first modifies `d` (Block 1), which feeds into `c` (Block 2), which modifies `b` (Block 2), and then the altered `b` updates `a` again and `d` again (Blocks 3–4). By the final block, every word has been touched.

The distribution of changed bits is uneven across words (b was most affected with 17 bits) because `b` passes through two XOR + rotation steps and is the last word updated, so it accumulates the most cascade effects. This result confirms that ChaCha's quarter-round achieves meaningful diffusion from a single input-bit change.

---

## Task 5: Critical Reflection

### Why does ChaCha use multiple rotations (16, 12, 8, 7)?

ChaCha uses four different rotation constants rather than repeating a single value for two reasons. First, using different amounts at each step ensures that bits are moved to distinct positions before each subsequent addition and XOR, so the same bit positions are never mixed twice in the same way during one quarter-round. If all four rotations were equal, certain bit positions could align repeatedly in ways that cancel effects or reduce mixing.

Second, the specific values 16, 12, 8, and 7 were selected by Bernstein through analysis to maximize the amount of diffusion per round. Together they ensure that after all four blocks, every bit of every output word has been influenced by bits at many different positions of every input word. The descending sequence (16 → 12 → 8 → 7) also means the rotation amounts are all distinct and non-complementary (none sums to 32 with another), which prevents structural symmetries that could be exploited in differential or linear cryptanalysis.

### How does the quarter-round contribute to diffusion?

The quarter-round achieves diffusion through the interleaving of its four operation blocks. Each block updates two words and immediately uses those modified values as inputs to the next block, forming a tight feedback chain: `a` affects `d` (Block 1), `d` affects `c` and `b` (Block 2), `b` affects `a` and `d` (Block 3), and `d` affects `c` and `b` again (Block 4). Because the operations alternate between the a/d pair and the c/b pair and then revisit both, every input word is updated at least twice and influences every other word before the quarter-round is complete.

An important design improvement over Salsa20 is precisely this double-update structure: in ChaCha, each state word is written twice during one quarter-round, which allows input differences to reach all four output words in a single pass rather than requiring additional rounds.

### Why are modular addition, XOR, and rotations effective together in ARX designs?

Modular addition is **non-linear** because of its carry chain: changing one bit can flip many higher bits, but the outcome depends on the values of all bits between the changed bit and the carry-out, making the relationship between input and output non-linear and hard to analyze algebraically. XOR is the opposite — it is **linear**, meaning it can be described as a matrix operation over GF(2) — but it is perfectly invertible, information-preserving, and extremely fast. Bit rotation is also linear (it is just a permutation of bit positions) but it disrupts the alignment that both addition and XOR depend on.

The effectiveness of combining all three comes from their complementary weaknesses: the non-linearity of addition resists linear cryptanalysis, the linearity of XOR prevents the carry asymmetry of addition from dominating, and rotation ensures that bits are redistributed across the word before the next addition so carries propagate through different bit positions each time. None of the three operations alone is sufficient for a secure cipher, but their combination produces strong confusion and diffusion without any lookup tables.

### What are a, b, c, d and what are their influences?

In the ChaCha20 cipher, the full internal state is a 4×4 matrix of 32-bit words. The quarter-round function operates on one column or one diagonal of that matrix at a time, selecting four words and labeling them a, b, c, d for the duration of the operation. In the full cipher, these four words correspond to different categories of state material: some positions hold fixed "expand 32-byte k" constants, others hold key bytes, and others hold the nonce and counter values.

Within a single quarter-round, `a` and `c` are the "addition targets" that receive the result of modular addition, and their updated values feed forward into the XOR of the other two words. `b` and `d` are the "rotation targets" that receive XOR updates and are then rotated. Because every word acts as both a source and a destination at different stages, a change in any single word ripples into all four outputs, as confirmed by the Task 8 experiments.

---

## Task 6: Avalanche Effect Analysis

**Source code:** `scripts/task6_avalanche.py`

```python
"""
Task 6: Avalanche Effect Analysis
Flip each bit position in each input word and measure output bit changes.
CSCI/CSCY 4407 - Assignment 1
"""

from task3_quarter_round import quarter_round


def count_differing_bits(x: int, y: int) -> int:
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


def avalanche_analysis(a, b, c, d, word_name: str, word_val: int, word_idx: int):
    """Flip every bit of one input word and record total output bit changes."""
    orig_inputs = [a, b, c, d]
    orig_out = quarter_round(a, b, c, d)

    results = []
    for bit in range(32):
        inputs = orig_inputs[:]
        inputs[word_idx] = word_val ^ (1 << bit)
        mod_out = quarter_round(*inputs)
        diff = total_bit_diff(orig_out, mod_out)
        results.append(diff)

    avg = sum(results) / len(results)
    return results, avg


if __name__ == "__main__":
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    words = [('a', a, 0), ('b', b, 1), ('c', c, 2), ('d', d, 3)]

    print("=== Task 6: Avalanche Effect Analysis ===")
    print("For each input word, flip every bit position and count total output bit changes.")
    print()

    for name, val, idx in words:
        results, avg = avalanche_analysis(a, b, c, d, name, val, idx)
        print(f"Input word '{name}' (0x{val:08x}):")
        print(f"  Bits changed per flip: {results}")
        print(f"  Average bits changed:  {avg:.2f} / 128")
        print(f"  Min: {min(results)}  Max: {max(results)}")
        print()

    # Summary across all inputs
    all_results = []
    for name, val, idx in words:
        results, _ = avalanche_analysis(a, b, c, d, name, val, idx)
        all_results.extend(results)
    overall_avg = sum(all_results) / len(all_results)
    print(f"Overall average bits changed (all words, all bit positions): {overall_avg:.2f} / 128")
```

**Method:** For each input word, flip every one of its 32 bit positions independently and count the total number of output bits (across all four words) that change compared to the unmodified output.

**Results:**

| Input Word | Avg Bits Changed / 128 | Min | Max |
|-----------|----------------------|-----|-----|
| a | 28.09 | 17 | 40 |
| b | 35.50 | 22 | 53 |
| c | 15.94 | 9 | 32 |
| d | 21.03 | 10 | 38 |
| **Overall** | **25.14** | | |

```
=== Task 6: Avalanche Effect Analysis ===
For each input word, flip every bit position and count total output bit changes.

Input word 'a' (0x11111111):
  Bits changed per flip: [36, 40, 34, 31, 28, 36, 30, 31, 31, 26, 22, 19, 25,
                          24, 22, 26, 36, 30, 24, 28, 24, 18, 17, 22, 35, 34,
                          20, 20, 33, 32, 26, 39]
  Average bits changed:  28.09 / 128
  Min: 17  Max: 40

Input word 'b' (0x01020304):
  Bits changed per flip: [28, 45, 41, 42, 53, 39, 35, 40, 38, 41, 27, 24, 30,
                          37, 31, 31, 38, 44, 29, 35, 43, 25, 22, 31, 40, 47,
                          25, 27, 26, 37, 39, 46]
  Average bits changed:  35.50 / 128
  Min: 22  Max: 53

Input word 'c' (0x9b8d6f43):
  Bits changed per flip: [9, 15, 15, 15, 12, 17, 13, 13, 12, 11, 24, 25, 9,
                          11, 10, 32, 15, 24, 17, 17, 21, 18, 17, 11, 13, 10,
                          31, 15, 16, 17, 14, 11]
  Average bits changed:  15.94 / 128
  Min: 9  Max: 32

Input word 'd' (0x01234567):
  Bits changed per flip: [36, 32, 28, 27, 24, 16, 12, 19, 18, 34, 38, 27, 21,
                          20, 18, 16, 26, 25, 18, 18, 18, 10, 13, 18, 15, 14,
                          12, 10, 21, 18, 16, 35]
  Average bits changed:  21.03 / 128
  Min: 10  Max: 38

Overall average bits changed (all words, all bit positions): 25.14 / 128
```

![alt text](task6.png)

**Analysis:**

The ideal avalanche criterion for a cryptographic primitive requires that flipping a single input bit changes each output bit with probability approximately 0.5, which corresponds to an average of 64 changed bits out of 128. The overall average observed here is 25.14 / 128, which is below the ideal. This is expected: a single ChaCha quarter-round is not a complete cipher and is not designed to achieve perfect diffusion in isolation. The full ChaCha20 cipher applies 20 rounds (10 double-rounds), each applying the quarter-round to all four columns and then all four diagonals, which accumulates the diffusion across the entire 512-bit state.

Even within one quarter-round, the results show that diffusion is meaningful and non-trivial. Changing any single bit of any input word causes changes in all four output words, and changes in `b` averaged 35.5 affected output bits. The variation across input words (c averaged only 15.94 while b averaged 35.50) reflects the fact that `c` enters the quarter-round later in the data-flow (Block 2) and has fewer opportunities to cascade before the function ends.

---

## Task 7: Rotation Constant Exploration

**Source code:** `scripts/task7_rotation.py`
```python
"""
Task 7: Rotation Constant Exploration
Compare diffusion with the standard ChaCha rotations vs. a modified set.
CSCI/CSCY 4407 - Assignment 1
"""

MASK32 = 0xFFFFFFFF


def rotl32(v: int, n: int) -> int:
    v &= MASK32
    return ((v << n) | (v >> (32 - n))) & MASK32


def quarter_round_custom(a: int, b: int, c: int, d: int,
                         r1: int = 16, r2: int = 12, r3: int = 8, r4: int = 7):
    """Quarter-round with configurable rotation constants."""
    a = (a + b) & MASK32; d ^= a; d = rotl32(d, r1)
    c = (c + d) & MASK32; b ^= c; b = rotl32(b, r2)
    a = (a + b) & MASK32; d ^= a; d = rotl32(d, r3)
    c = (c + d) & MASK32; b ^= c; b = rotl32(b, r4)
    return a, b, c, d


def count_differing_bits(x: int, y: int) -> int:
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


def diffusion_experiment(a, b, c, d, bit_pos: int, r1=16, r2=12, r3=8, r4=7):
    """Flip one bit in 'a' and return total changed bits in output."""
    orig_out = quarter_round_custom(a, b, c, d, r1, r2, r3, r4)
    mod_out  = quarter_round_custom(a ^ (1 << bit_pos), b, c, d, r1, r2, r3, r4)
    return total_bit_diff(orig_out, mod_out)


if __name__ == "__main__":
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    # Standard ChaCha rotation constants
    standard = (16, 12, 8, 7)

    # Modified variants to test, changing one constant at a time
    variants = [
        ("Standard (16,12,8,7)",  16, 12,  8,  7),
        ("Modified r1=15",        15, 12,  8,  7),
        ("Modified r1=17",        17, 12,  8,  7),
        ("Modified r2=11",        16, 11,  8,  7),
        ("Modified r3=9",         16, 12,  9,  7),
        ("Modified r4=6",         16, 12,  8,  6),
    ]

    BIT_POS = 0  # flip LSB of a for comparison

    print("=== Task 7: Rotation Constant Exploration ===")
    print(f"Flipping bit {BIT_POS} of 'a' for each rotation variant.")
    print()
    print(f"{'Variant':<28} {'Bits Changed':>14}")
    print("-" * 44)
    for label, r1, r2, r3, r4 in variants:
        diff = diffusion_experiment(a, b, c, d, BIT_POS, r1, r2, r3, r4)
        print(f"  {label:<26} {diff:>6} / 128")

    print()
    print("Extended: average over all 32 bit positions in 'a'")
    print(f"{'Variant':<28} {'Avg Bits Changed':>18}")
    print("-" * 48)
    for label, r1, r2, r3, r4 in variants:
        diffs = [diffusion_experiment(a, b, c, d, bit, r1, r2, r3, r4) for bit in range(32)]
        avg = sum(diffs) / 32
        print(f"  {label:<26} {avg:>10.2f} / 128")
```

**Method:** Replace one rotation constant at a time with a neighbor value (±1) and compare the average number of output bits changed across all 32 bit-flip positions in `a`.

**Results:**

| Rotation Constants | Bits changed (bit 0 of a) | Avg over all 32 bit positions of a |
|-------------------|--------------------------|-------------------------------------|
| Standard (16,12,8,7) | 36 | 28.09 |
| r1 = 15 | 24 | 28.06 |
| r1 = 17 | 24 | 30.34 |
| r2 = 11 | 44 | 31.28 |
| r3 = 9 | 36 | 27.97 |
| r4 = 6 | 36 | 28.09 |

```
=== Task 7: Rotation Constant Exploration ===
Flipping bit 0 of 'a' for each rotation variant.

Variant                        Bits Changed
--------------------------------------------
  Standard (16,12,8,7)           36 / 128
  Modified r1=15                 24 / 128
  Modified r1=17                 24 / 128
  Modified r2=11                 44 / 128
  Modified r3=9                  36 / 128
  Modified r4=6                  36 / 128

Extended: average over all 32 bit positions in 'a'
Variant                        Avg Bits Changed
------------------------------------------------
  Standard (16,12,8,7)            28.09 / 128
  Modified r1=15                  28.06 / 128
  Modified r1=17                  30.34 / 128
  Modified r2=11                  31.28 / 128
  Modified r3=9                   27.97 / 128
  Modified r4=6                   28.09 / 128
```

![alt text](task7.png)

**Analysis:**

Changing any single rotation constant shifts the average diffusion — sometimes up (r1=17 gives 30.34, r2=11 gives 31.28), sometimes slightly down (r3=9 gives 27.97), sometimes negligibly (r4=6 is identical to the standard). However, these averages only measure diffusion from `a` across 32 bit positions, which is a narrow view. The rotation constants matter not just for average diffusion from one input word, but for the **worst-case minimum** across all possible inputs and all four input words — a criterion the original averages do not fully capture.

The ChaCha designers selected 16, 12, 8, 7 through careful analysis to maximize the minimum diffusion uniformly across all input positions, all input words, and all bit positions. A change that raises the average for one word may reduce it for another. The experiment also shows that small deviations (e.g., changing 16 to 15 or 17) can visibly affect specific bit-flip cases (single-flip result drops from 36 to 24 for r1 variants), suggesting the standard constants are near-optimal for the specific arithmetic relationships used in ChaCha's structure.

---

## Task 8: Input Word Influence Analysis

**Source code:** `scripts/task8_influence.py`

```python
"""
Task 8: Input Word Influence Analysis
Flip one bit in each input word (a, b, c, d) separately and compare outputs.
CSCI/CSCY 4407 - Assignment 1
"""

from task3_quarter_round import quarter_round


def count_differing_bits(x: int, y: int) -> int:
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


if __name__ == "__main__":
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    BIT_POS = 0  # bit to flip in each experiment

    orig_out = quarter_round(a, b, c, d)

    experiments = [
        ('a', [a ^ (1 << BIT_POS), b, c, d]),
        ('b', [a, b ^ (1 << BIT_POS), c, d]),
        ('c', [a, b, c ^ (1 << BIT_POS), d]),
        ('d', [a, b, c, d ^ (1 << BIT_POS)]),
    ]

    print("=== Task 8: Input Word Influence Analysis ===")
    print(f"Flipping bit {BIT_POS} in each input word separately.\n")
    print(f"Original output: a=0x{orig_out[0]:08x}  b=0x{orig_out[1]:08x}  "
          f"c=0x{orig_out[2]:08x}  d=0x{orig_out[3]:08x}")
    print()

    labels = ['a_out', 'b_out', 'c_out', 'd_out']

    for name, inputs in experiments:
        mod_out = quarter_round(*inputs)
        per_word = [count_differing_bits(o, m) for o, m in zip(orig_out, mod_out)]
        total = sum(per_word)
        print(f"Flipping bit {BIT_POS} in '{name}':")
        print(f"  Modified output: a=0x{mod_out[0]:08x}  b=0x{mod_out[1]:08x}  "
              f"c=0x{mod_out[2]:08x}  d=0x{mod_out[3]:08x}")
        word_diff_str = "  ".join(f"{lbl}:{d:>2}" for lbl, d in zip(labels, per_word))
        print(f"  Per-word bit diff: {word_diff_str}")
        print(f"  Total bits changed: {total} / 128")
        print()
```
**Method:** Flip bit 0 of each input word independently (one at a time) and measure per-output-word bit changes.

**Results:**

| Flipped Input | a_out changed | b_out changed | c_out changed | d_out changed | Total |
|--------------|:---:|:---:|:---:|:---:|:---:|
| a (bit 0) | 4 | 17 | 10 | 5 | 36 |
| b (bit 0) | 4 | 10 | 8 | 6 | 28 |
| c (bit 0) | 1 | 4 | 3 | 1 | 9 |
| d (bit 0) | 5 | 16 | 9 | 6 | 36 |

```
=== Task 8: Input Word Influence Analysis ===
Flipping bit 0 in each input word separately.

Original output: a=0xea2a92f4  b=0xcb1cf8ce  c=0x4581472e  d=0x5881c4bb

Flipping bit 0 in 'a':
  Modified output: a=0x3a2a92d4  b=0x4a8c0f37  c=0x468266de  d=0x5981e46b
  Per-word bit diff: a_out: 4  b_out:17  c_out:10  d_out: 5
  Total bits changed: 36 / 128

Flipping bit 0 in 'b':
  Modified output: a=0xda2a82f5  b=0x439490c0  c=0x489047fe  d=0x5b91c58b
  Per-word bit diff: a_out: 4  b_out:10  c_out: 8  d_out: 6
  Total bits changed: 28 / 128

Flipping bit 0 in 'c':
  Modified output: a=0xea2a82f4  b=0xc314f94e  c=0x4591472d  d=0x5891c4bb
  Per-word bit diff: a_out: 1  b_out: 4  c_out: 3  d_out: 1
  Total bits changed: 9 / 128

Flipping bit 0 in 'd':
  Modified output: a=0x3a2a92d5  b=0x4a8c8f37  c=0x468267de  d=0x5981e56b
  Per-word bit diff: a_out: 5  b_out:16  c_out: 9  d_out: 6
  Total bits changed: 36 / 128
```

![alt text](task8.png)

**Analysis:**

In every experiment, a change in one input word produced measurable changes in **all four output words**, confirming complete cross-word influence. The data-flow explains why: in Block 1, `a` directly feeds into `d` via addition and XOR; in Block 2, the updated `d` modifies `c` and `b`; in Block 3, updated `b` modifies `a` again; and in Block 4, `d` is modified once more. This chain means no word is isolated; every word both receives and contributes changes at some stage.

The influence is not symmetric. Input word `c` had by far the weakest impact (total 9 changed bits), because `c` first appears as a receiver (Block 2) and is not re-read by the operations that update `a` and `d` in Block 3. A change introduced at a late stage in the data-flow has less time to cascade. In contrast, changes in `a` and `d` propagate from the very first block and accumulate through all four blocks, producing 36 changed output bits each.

---

## Task 9: Reduced Transformation Analysis

**Source code:** `scripts/task9_reduced.py`
```python
"""
Task 9: Reduced Transformation Analysis
Observe the state after each of the four operation blocks to see diffusion building up.
CSCI/CSCY 4407 - Assignment 1
"""

MASK32 = 0xFFFFFFFF


def rotl32(v: int, n: int) -> int:
    v &= MASK32
    return ((v << n) | (v >> (32 - n))) & MASK32


def count_differing_bits(x: int, y: int) -> int:
    return bin(x ^ y).count('1')


def total_bit_diff(orig: tuple, modified: tuple) -> int:
    return sum(count_differing_bits(o, m) for o, m in zip(orig, modified))


def quarter_round_staged(a: int, b: int, c: int, d: int):
    """Run the quarter-round block by block, capturing state after each block."""
    snapshots = {}

    # Block 1: a += b; d ^= a; d <<<= 16
    a = (a + b) & MASK32
    d ^= a
    d = rotl32(d, 16)
    snapshots['after_block_1'] = (a, b, c, d)

    # Block 2: c += d; b ^= c; b <<<= 12
    c = (c + d) & MASK32
    b ^= c
    b = rotl32(b, 12)
    snapshots['after_block_2'] = (a, b, c, d)

    # Block 3: a += b; d ^= a; d <<<= 8
    a = (a + b) & MASK32
    d ^= a
    d = rotl32(d, 8)
    snapshots['after_block_3'] = (a, b, c, d)

    # Block 4: c += d; b ^= c; b <<<= 7
    c = (c + d) & MASK32
    b ^= c
    b = rotl32(b, 7)
    snapshots['after_block_4'] = (a, b, c, d)

    return snapshots


if __name__ == "__main__":
    a = 0x11111111
    b = 0x01020304
    c = 0x9b8d6f43
    d = 0x01234567

    BIT_POS = 0  # bit to flip in 'a'

    orig_stages   = quarter_round_staged(a, b, c, d)
    mod_stages    = quarter_round_staged(a ^ (1 << BIT_POS), b, c, d)

    print("=== Task 9: Reduced Transformation Analysis ===")
    print(f"Input:  a=0x{a:08x}  b=0x{b:08x}  c=0x{c:08x}  d=0x{d:08x}")
    print(f"Flipping bit {BIT_POS} of 'a'. Tracking diffusion block by block.\n")

    for stage in ['after_block_1', 'after_block_2', 'after_block_3', 'after_block_4']:
        o = orig_stages[stage]
        m = mod_stages[stage]
        diff = total_bit_diff(o, m)
        print(f"{stage}:")
        print(f"  Original: a=0x{o[0]:08x}  b=0x{o[1]:08x}  c=0x{o[2]:08x}  d=0x{o[3]:08x}")
        print(f"  Modified: a=0x{m[0]:08x}  b=0x{m[1]:08x}  c=0x{m[2]:08x}  d=0x{m[3]:08x}")
        print(f"  Total bits changed: {diff} / 128")
        print()
```

**Method:** Flip bit 0 of `a` and capture the state after each operation block, counting total output bits that differ from the unmodified run at each stage.

**Results:**

| Stage | Bits Changed / 128 |
|-------|:-----------------:|
| After Block 1 | 2 |
| After Block 2 | 20 |
| After Block 3 | 27 |
| After Block 4 (final) | 36 |

```
=== Task 9: Reduced Transformation Analysis ===
Input:  a=0x11111111  b=0x01020304  c=0x9b8d6f43  d=0x01234567
Flipping bit 0 of 'a'. Tracking diffusion block by block.

after_block_1:
  Original: a=0x12131415  b=0x01020304  c=0x9b8d6f43  d=0x51721330
  Modified: a=0x12131414  b=0x01020304  c=0x9b8d6f43  d=0x51731330
  Total bits changed: 2 / 128

after_block_2:
  Original: a=0x12131415  b=0xd8177edf  c=0xecff8273  d=0x51721330
  Modified: a=0x12131414  b=0x28177ec0  c=0xed008273  d=0x51731330
  Total bits changed: 20 / 128

after_block_3:
  Original: a=0xea2a92f4  b=0xd8177edf  c=0xecff8273  d=0x5881c4bb
  Modified: a=0x3a2a92d4  b=0x28177ec0  c=0xed008273  d=0x5981e46b
  Total bits changed: 27 / 128

after_block_4:
  Original: a=0xea2a92f4  b=0xcb1cf8ce  c=0x4581472e  d=0x5881c4bb
  Modified: a=0x3a2a92d4  b=0x4a8c0f37  c=0x468266de  d=0x5981e46b
  Total bits changed: 36 / 128
```

![alt text](task9.png)

**Analysis:**

The progression 2 → 20 → 27 → 36 shows diffusion growing with each block. After Block 1, only 2 bits differ: the single flipped bit in `a` has propagated into `a` (via the addition) and `d` (via XOR), affecting only 2 bit positions. The change in `b` and `c` is zero because Block 1 does not touch them.

The largest single jump occurs between Blocks 1 and 2 (from 2 to 20 changed bits). Block 2 takes the modified `d`, which already has 1 differing bit from the rotation, and feeds it into `c` via addition (where carry propagation amplifies it), then XORs the modified `c` into `b`, and rotates `b`. This cascade is responsible for the dramatic increase: addition's carry chain causes a 1-bit difference in `d` to produce multiple changed bits in `c`, which in turn XORs into `b`.

Blocks 3 and 4 continue accumulating changes (27 and 36 respectively), but with smaller increments because the additional cross-word mixing is building on an already-disrupted state. This staged analysis illustrates that the **second block is the critical amplification stage** in the quarter-round's diffusion process.

---

## Task 10: Reflection on ARX Cryptographic Design

ChaCha's membership in the ARX family means it builds all of its security from modular addition (A), bit rotation (R), and XOR (X), three operations that are individually simple and inexpensive, but together create a powerful cryptographic primitive.

Modular addition provides the essential **non-linearity** that resists algebraic attacks. Because of carry propagation, a single bit change in either operand can affect every more-significant bit in the result, depending on the intermediate carry chain. This behavior cannot be described by a linear equation over GF(2), which is the algebraic structure that linear cryptanalysis exploits. Without a non-linear operation, a cipher can be broken by solving a system of linear equations, but addition's carries make this infeasible.

XOR contributes **confusion and perfect invertibility**. Unlike addition, XOR treats each bit position independently, so it does not introduce carry artifacts. It is its own inverse (`a XOR b XOR b = a`), which is essential for decryption without needing separate inverse operations. XOR is also perfectly balanced: for any fixed value of one operand, the output distributes uniformly over all bit patterns as the other operand varies. This uniformity prevents statistical biases that could be exploited.

Bit rotation provides **diffusion across bit positions** without information loss. After an addition, bits in higher positions have been influenced by carries from lower positions, but lower positions have not been influenced by higher ones — rotation corrects this asymmetry by moving high bits to low positions. The next addition then propagates carries through the bits that rotation brought down, creating bidirectional influence that would not exist with addition alone. By using four distinct rotation amounts (16, 12, 8, 7), ChaCha ensures that bits are spread to different positions at each step, making it impossible for a bit to avoid mixing with all other bits during the quarter-round.

Taken together, the three operations achieve what Shannon described as the two requirements of a secure cipher: **confusion** (obscuring the relationship between key/input and output, provided by the non-linearity of addition combined with XOR's uniformity) and **diffusion** (ensuring every output bit depends on many input bits, provided by rotation and the cross-word update structure of the quarter-round). The result is a cipher that is fast on all hardware — requiring no lookup tables, no branching, and no byte-level operations that would introduce cache-timing vulnerabilities — while maintaining strong cryptographic properties.

---

## References

- D. J. Bernstein, "ChaCha, a variant of Salsa20," Jan. 2008. Available: https://cr.yp.to/chacha/chacha-20080120.pdf
- D. J. Bernstein, "The Salsa20 family of stream ciphers," in *New Stream Cipher Designs*, Springer, 2008, pp. 84–97.
- N. Ferguson, B. Schneier, and T. Kohno, *Cryptography Engineering*. Wiley, 2010.
