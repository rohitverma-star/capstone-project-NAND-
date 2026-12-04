// Box.asm  -  K = 1
// Box: starts at row 1, 20 rows tall, 2 word(s) = 32 pixels wide, from left edge.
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
    @16416         // SCREEN + 32*1
    D=A
    @addr           // address of first word of current row
    M=D
    @20
    D=A
    @rows           // rows left to draw
    M=D
(ROWLOOP)
    @2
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
