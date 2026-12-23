        include "src/hardware.i"
        section StarCode,code
        xdef Start,DemoLoop
; Refined Star Ways: original Copper colours and 32x28 font, four pixels
; per PAL frame. No historical fixed RAM destinations or packed payload.
Start:
        movem.l d2-d7/a2-a6,-(sp)
        move.l 4.w,a6
        lea GraphicsName(pc),a1
        moveq #0,d0
        jsr OpenLibrary(a6)
        move.l d0,GraphicsBase
        beq.w NoGraphics
        move.l d0,a6
        jsr OwnBlitter(a6)
        jsr WaitBlit(a6)
        move.w DMACONR,d0
        andi.w #$01e0,d0
        move.w d0,SavedDisplayDMA
        move.l GfxView(a6),SavedView
        move.l GfxLOF(a6),SavedLOF
        suba.l a1,a1
        jsr LoadView(a6)
        jsr WaitTOF(a6)
        jsr WaitTOF(a6)
        move.l 4.w,a6
        jsr Forbid(a6)
        move.w #$01e0,DMACON
        move.w #$8240,DMACON

        ; HUNK BSS_C owns both bitplanes. Each has a two-byte guard
        ; before the display pointer, just as in the original blit.
        lea ScrollDMA,a0
        move.w #(ScrollDMAEnd-ScrollDMA)/4-1,d0
.clear:
        clr.l (a0)+
        dbra d0,.clear
        lea ScrollText,a0
        move.l a0,ScrollCursor
        clr.w ScrollTick
        bsr.w InsertGlyph
        lea PlanePointers,a0
        move.l #ScrollPlaneA+2,d0
        move.w d0,6(a0)
        swap d0
        move.w d0,2(a0)
        move.l #ScrollPlaneB+2,d0
        move.w d0,14(a0)
        swap d0
        move.w d0,10(a0)
        move.l GraphicsBase,a6
        move.l #CopperProgram,GfxLOF(a6)
        move.l #CopperProgram,COP1LC
        clr.w COPJMP1
        move.w #$8380,DMACON

DemoLoop:
        bsr.w WaitRaster240
        bsr.w TickScroller
        btst #6,CIAA_PRA
        bne.s DemoLoop

        bsr.w WaitBlitter
        move.w #$01e0,DMACON
        move.l GraphicsBase,a6
        move.l SavedLOF,GfxLOF(a6)
        move.l SavedView,a1
        jsr LoadView(a6)
        move.l GfxCopInit(a6),COP1LC
        move.l GfxCopInit(a6),COP2LC
        clr.w COPJMP1
        move.w #$01e0,DMACON
        move.w SavedDisplayDMA,d0
        ori.w #$8000,d0
        move.w d0,DMACON
        move.l 4.w,a6
        jsr Permit(a6)
        move.l GraphicsBase,a6
        jsr WaitTOF(a6)
        jsr WaitTOF(a6)
        jsr DisownBlitter(a6)
        move.l GraphicsBase,a1
        move.l 4.w,a6
        jsr CloseLibrary(a6)
        moveq #0,d0
        bra.s ReturnDOS
NoGraphics:
        moveq #20,d0
ReturnDOS:
        movem.l (sp)+,d2-d7/a2-a6
        rts

; Synchronize to the original scanline, once per frame.
WaitRaster240:
.leave:
        cmpi.b #$f0,$dff006
        beq.s .leave
.wait:
        cmpi.b #$f0,$dff006
        bne.s .wait
        btst #0,VPOSR+1
        bne.s .wait
        rts

TickScroller:
        bsr.w WaitBlitter
        move.w #$c9f0,BLTCON0
        clr.w BLTCON1
        move.l #$ffffffff,BLTAFWM
        clr.w BLTAMOD
        clr.w BLTDMOD
        move.l #ScrollPlaneA+2,BLTAPTH
        move.l #ScrollPlaneA,BLTDPTH
        move.w #$0799,BLTSIZE
        bsr.w WaitBlitter
        move.l #ScrollPlaneB+2,BLTAPTH
        move.l #ScrollPlaneB,BLTDPTH
        move.w #$0799,BLTSIZE
        bsr.w WaitBlitter
        addq.w #1,ScrollTick
        cmpi.w #8,ScrollTick
        bne.s .done
        clr.w ScrollTick
        bsr.s InsertGlyph
.done:
        rts

InsertGlyph:
        moveq #32,d0
        move.l ScrollCursor,a0
        cmpa.l #ScrollTextEnd,a0
        bhs.s .store
        move.b (a0)+,d0
        cmpa.l #ScrollTextEnd,a0
        blo.s .store
        lea ScrollText,a0
.store:
        move.l a0,ScrollCursor
        ; Unsupported characters are rendered as spaces, not out-of-bounds.
        cmpi.w #32,d0
        blo.s .blank
        cmpi.w #91,d0
        bls.s .valid
.blank:
        moveq #32,d0
.valid:
        sub.w #32,d0
        divu #10,d0
        moveq #0,d1
        move.w d0,d1
        mulu #1120,d1
        swap d0
        andi.l #$ffff,d0
        lsl.l #2,d0
        add.l d1,d0
        lea ScrollFont,a0
        adda.l d0,a0
        lea ScrollPlaneA+48,a1
        bsr.s CopyGlyph
        lea $1a40(a0),a0
        lea ScrollPlaneB+48,a1
CopyGlyph:
        move.l a0,a2
        moveq #27,d1
.rows:
        move.l (a2),(a1)
        lea 40(a2),a2
        lea 48(a1),a1
        dbra d1,.rows
        rts

WaitBlitter:
        tst.w DMACONR
.wait:
        btst #6,DMACONR
        bne.s .wait
        rts
GraphicsName: dc.b "graphics.library",0
        even

        section StarData,data
ScrollFont: incbin "assets/display/scroll-font-planes.bin"
ScrollText: incbin "assets/scrolltext.txt"
ScrollTextEnd:
        even
        section StarState,bss
GraphicsBase: ds.l 1
SavedView: ds.l 1
SavedLOF: ds.l 1
ScrollCursor: ds.l 1
SavedDisplayDMA: ds.w 1
ScrollTick: ds.w 1
        section StarDMA,bss_c
ScrollDMA:
ScrollPlaneA: ds.b $600
ScrollPlaneB: ds.b $600
ScrollDMAEnd:
        include "src/copper.s"
