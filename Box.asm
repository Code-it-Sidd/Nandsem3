// Capstone Project: Make the Computer Draw a Box
// Student: Anant Kumar | Roll No: 2501730189 | K = 15
// Row = 15, Height = 20, Width = 32 pixels, Start Address = 16864

(START)
    @KBD
    D=M
    @SET_BLACK
    D;JNE

(SET_WHITE)
    @COLOR
    M=0
    @DRAW
    0;JMP

(SET_BLACK)
    @COLOR
    M=-1

(DRAW)
    @16864
    D=A
    @PTR
    M=D

    @20
    D=A
    @ROWS
    M=D

(ROW_LOOP)
    @COLOR
    D=M
    @PTR
    A=M
    M=D

    @PTR
    M=M+1
    @COLOR
    D=M
    @PTR
    A=M
    M=D

    @31
    D=A
    @PTR
    M=D+M

    @ROWS
    MD=M-1
    @ROW_LOOP
    D;JGT

    @START
    0;JMP
