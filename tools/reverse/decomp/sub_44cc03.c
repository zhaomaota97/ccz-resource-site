char sub_44cc03(void)
{
    unsigned int v3;  // ecx
    char v4;  // al
    unsigned int v0;  // [bp-0xc]
    unsigned int i;  // [bp-0x8]

    v0 = v3;
    for (*((char *)&i) = 0; (i & 255) < 115; *((char *)&i) = (char)i + 1)
    {
        if ((char)sub_418c90() == 2 && !sub_472c90())
            sub_441744(0, 0);
        v4 = (char)i + 1;
    }
    return v4;
}
