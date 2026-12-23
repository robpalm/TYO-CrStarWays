# Star Ways — original binary map

## Verified static analysis

- HUNK_CODE: 15,220 bytes, no relocation records.
- Original SHA-256: `cced72df445286951ee5ccfd585367dc2523067fc543b6ffa0b2f27b123eed7b`.
- Loader code starts at file offset $20; literal TETRAGON marker at $e4.
- The first stage expands backwards to $7933f..$7ffff (27,841 bytes), backwards bitstream at file offset $120, length $3a74 with final output-length long. SHA-256 `1d35f0dac0bcf4cbe9f7015a14a012d775a7c85da709c463f408b0fc1cd419d4`. No embedded checksum is present.
- The second stage expands $25 escapes/runs from that buffer to $20000..$7ffff (393,216 bytes). SHA-256 `222d5391197c451fb408f8d3398ba6694702ff55f0b610350b2701c03f2eca0c`.
- Verified original active text dates the release to 28 February 1988.
- Decode again with `python3 tools/decode-tetragon.py`; files are written under `analysis/generated/tetragon/`. This exact-original recipe refuses other files.

| Original address | Purpose |
| --- | --- |
| $28000 | Main entry, graphics.library open, Forbid/Permit |
| $28086–$280d9 | Three 14-word gradient tables |
| $280ec–$281d3 | Copper head and tail, separated by zero long |
| $281d4 | Raster 240 wait |
| $281ee | Generate 28-line Copper gradient |
| $2827a | Insert next font glyph |
| $282dc | Calculate glyph offset (10 columns, 40-byte row, 28 rows) |
| $2831e | 2 Blitter jobs, $c9f0, $0799, every eighth tick insert glyph |
| $283bc | Active 336-byte scrolltext, FF terminator |
| $28550 | Generated Copperlist in original RAM |
| $70000–$7347f | 2 font planes, 6,720 bytes each; matches Joe Blade exactly |
| $73800 / $73e00 | Scroll bitplanes, zeroed in original image |

The active intro does not program Paula or install an audio replay. Other disconnected memory fragments are excluded from Refined. The original Copper tail's $a001 wait occurs after the generated $ac01 wait and is preserved as written, rather than silently changing the raster pattern.

Refined uses HUNK DATA_C for Copper and BSS_C for scroll buffers, including two-byte pre-guards. The original font is included as immutable normal data; glyphs are copied by CPU. Dynamic graphics.library, Blitter ownership and view restoration replace dependence on pre-existing hardware state. No audio resources are acquired.


## Emulator validation

- A500 KS1.3, PAL, 512 KiB Chip: original ADF at 25 s matched Refined frame 37 of the capture starting at 22.5 s, pixel for pixel (716 × 540). Startup duration differs because packing is no longer needed.
- A500 direct run returned status 0 at 20.135 s after a left mouse click at 20 s.
- A1000 KS1.2, PAL, 512 KiB Chip: Refined ADF scroller verified at 80 s, left-click exit verified at DOS 1.2 prompt at 85 s.
- 27 tests pass, including the complete hash-checked static decoding recipe.
