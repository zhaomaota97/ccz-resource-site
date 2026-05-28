int sub_44c601(void)
{
    int v3;  // ecx
    int v4;  // eax
    int v5;  // eax
    int i;  // [bp-0xc]
    int v1;  // [bp-0x8]

    v4 = sub_410990(v3);
    v1 = v4;
    for (i = 0; i < v1; i = v4)
    {
        sub_4180c1(0);
        sub_47eac4(0);
        v5 = sub_44f7b0();
        if (!v5)
            return v5;
        v4 = i + 1;
    }
    return v4;
}
