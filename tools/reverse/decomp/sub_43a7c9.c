extern unsigned int g_4b2c1c;

unsigned int sub_43a7c9(char *a0, unsigned int a1, char a2)
{
    int v3;  // eax
    char v4;  // al
    int v5;  // eax
    unsigned short *ptr;  // eax
    int v7;  // eax
    int v8;  // edx
    int v9;  // edx
    int v10;  // ecx
    unsigned int v11;  // eax
    unsigned short v0;  // [bp-0x10]
    unsigned int v1;  // [bp-0xc]
    unsigned int v2;  // [bp-0x8]

    v3 = _INSERT(0, 0, a2);
    v4 = sub_438308(a0 + 6, v3, 8, 255, 255, 1, a0);
    *((char *)&v2) = v4;
    if ((char)v2 != 255)
    {
        g_4b2c1c = 1;
        v5 = _INSERT(v4, 0, a2);
        return sub_438308(a0 + 6, v5, 4, 255, 255, 1);
    }
    *((char *)&v2) = sub_438308(a0 + 6, 255, 8, 255, 255, 1);
    if ((char)v2 == 255)
        return sub_4065a0(a0 + 6);
    ptr = sub_403360();
    v0 = *(ptr);
    *((char *)&v1) = 0;
    v7 = _INSERT(ptr, 0, a0[7]);
    v8 = _INSERT(a0, 0, a0[6]);
    if ((char)sub_438308(&v0, 255, 2, v8, v7, 1) != 1)
    {
        v9 = _INSERT(0, 0, a0[7]);
        v10 = _INSERT(a0, 0, a0[6]);
        if ((char)sub_438308(&v0, 255, 2, v10, v9, 0) != 255)
            *((char *)&v1) = 1;
    }
    else
    {
        *((char *)&v1) = 1;
    }
    v11 = v1 & 255;
    if (v11)
    {
        sub_437e2e(&v0, a0 + 6, _INSERT(0, 0, a2), 1);
        v11 = sub_438308(a0 + 6, _INSERT(0, 0, a2), 4, 255, 255, 1);
    }
    return v11;
}
