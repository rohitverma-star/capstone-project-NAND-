"""Writes Box.asm for your K:  python make_box.py K"""
import sys
K = int(sys.argv[1])
W = (K % 4) + 1                # width in words (16 pixels each)
START = 16384 + 32 * K         # SCREEN + 32*K
asm = f"""// Box.asm  -  K = {K}
// Box: starts at row {K}, 20 rows tall, {W} word(s) = {16*W} pixels wide, from left edge.
// Black while any key is pressed, white when released.

(MAIN)
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed -> go to BLACK
    @color
    M=0             // no key -> white
    @PAINT
    0;JMP
(BLACK)
    @color
    M=-1            // key -> black (all 16 bits = 1)
(PAINT)
    @{START}         // SCREEN + 32*{K}
    D=A
    @addr           // address of first word of current row
    M=D
    @20
    D=A
    @rows           // rows left to draw
    M=D
(ROWLOOP)
    @{W}
    D=A
    @cols           // words left in this row
    M=D
    @addr
    D=M
    @p              // p = pointer to current word
    M=D
(COLLOOP)
    @color
    D=M
    @p
    A=M
    M=D             // RAM[p] = color
    @p
    M=M+1
    @cols
    MD=M-1
    @COLLOOP
    D;JGT
    @32
    D=A
    @addr
    M=D+M           // next row (+32 words)
    @rows
    MD=M-1
    @ROWLOOP
    D;JGT
    @MAIN
    0;JMP
"""
open("Box.asm", "w").write(asm)
print(f"Box.asm written: row {K}, 20 tall, {16*W} px wide, start address {START}")
