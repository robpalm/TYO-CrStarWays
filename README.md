# Star Ways Intro

**The Young Ones · 28 February 1988**

A restoration of the standalone Amiga intro for the Star Ways release, not the associated commercial game.

![Refined version running in Copperline](assets/preview/refined-a500.png)

## History

The original active scrolltext gives the exact release date, 28 February 1988, and identifies Fenzie of The Young Ones. [Janeway's Fenzie entry](https://janeway.exotica.org.uk/author.php?id=5806) records February 1988. The text specifically credits the crack to Fenzie; it does not explicitly identify the intro coder.

## Original and Refined

- **Original:** unchanged TETRAGON-packed HUNK executable, `original/TYO-CrStarWays`.
- **Refined:** readable, relocatable Motorola 68000 source, producing `build/TYO-CrStarWays-2026` and a bootable ADF.

## Demo structure

A blue screen fades into a black horizontal band. The Copper changes three text colours on 28 individual raster lines, cycling three 14-entry colour tables. The Blitter moves a two-plane 32×28 scroll font left by four pixels per PAL frame. A new character is inserted every eight updates. Left click returns to AmigaDOS.

## Technical challenges

The original includes two packing layers: a backwards bitstream decoder with the TETRAGON signature, followed by marker-$25 run-length expansion. The final image spans $20000–$7ffff, with entry at $28000. The active intro uses only a small portion of this image; unrelated memory fragments are not included in Refined.

The original places its Copperlist, font, scroll planes and internal pointers at fixed addresses. It dynamically opens graphics.library, but changes the graphics library Copperlist pointer directly and does not close the library. See [analysis/baseline.md](analysis/baseline.md).

## Refined implementation

- No runtime unpacking or fixed Chip RAM load addresses.
- Relocated code and data, with HUNK CHIP sections for the Copperlist and scroll buffers.
- Dynamic graphics.library handling, explicit Blitter ownership, system view/DMA restoration and safe exit.
- Original Copperlist register values, colour tables, font data, Blitter shift and glyph cadence retained.
- Editable ASCII scrolltext; unsupported glyphs render as spaces.

## Graphics and assets

[Scroll font preview](assets/preview/scroll-font.png)

The font is organized as 10×6 glyphs of 32×28 pixels, in two bitplanes. It is byte-for-byte identical to the font used in Joe Blade Intro, where Fenzie confirms Lorien created all the graphics. The Lorien signature is visible in the font sheet.

## Music

There is no music or Paula replay in the active original intro. Refined preserves that silence.

## Build and run

The common VS Code configuration is identical to the toolkit's other demos.

- **Cmd+Shift+B** builds Refined with vasm and vlink.
- **Amiga: ADF Refined** builds a bootable disk.
- **Amiga: ADF Original** wraps the untouched original.
- Run the A500/KS1.3 profile, or boot the ADF with A500/KS1.3 or A1000/KS1.2.

Refined builds without the original archive or the private template repository.

## Compatibility and verification

| Configuration | Result |
| --- | --- |
| A500, Kickstart 1.3, PAL, 512 KB Chip | ADF display verified; direct launch returns to AmigaDOS with status 0 |
| A1000, Kickstart 1.2, PAL, 512 KB Chip | ADF display verified; left click returns to DOS 1.2 |
| Later Kickstarts or physical hardware | Not yet tested |

The aligned original and Refined A500 screenshots match all 386,640 pixels. All 27 tests pass.

## Scrolltext

The original uppercase text used by the build is [assets/scrolltext.txt](assets/scrolltext.txt). A formatted reading copy is [docs/original-scrolltext.txt](docs/original-scrolltext.txt).

> 'Starways' cracked by Fenzie of The Young Ones, 28 Feb 1988....
>
> The Young Ones sends greetings to the following teams: Defjam, Bamiga Sector One, Lorien, Risky Business Boys, M.E.S, Tetragon, SAS, Northern Lights, AXA, TTA.
>
> .... That was all for this time!! Bye!

## Credits

- **Release:** Fenzie (as credited in the original text), The Young Ones.
- **Scroll font:** Lorien (identical original asset from Joe Blade, credited by Fenzie).
- **Packing:** the original loader contains the TETRAGON signature.
- Thanks to the original demoscene contributors and those who preserved the binary.

## Preservation

The 15,256-byte original remains unchanged, SHA-256 `cced72df445286951ee5ccfd585367dc2523067fc543b6ffa0b2f27b123eed7b`. This repository preserves the intro, not the associated game.
