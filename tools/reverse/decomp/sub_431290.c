void sub_431290(char a0)
{
    unsigned long v4;  // ldt
    unsigned long v5;  // gdt
    unsigned short v6;  // fs
    unsigned long v7;  // 4128
    unsigned long v8;  // 4137
    int v9;  // eax
    int v11;  // eax
    unsigned long v13;  // 4111
    int i;  // [bp-0x11c]
    unsigned int v1;  // [bp-0x10]
    unsigned int v2;  // [bp-0xc]
    char v3;  // [bp-0x8], Other Possible Types: unsigned int

    v3 = 4294967295;
    v2 = sub_485395;
    v7 = _ccall(v4, v5, (unsigned int)v6, 0);
    v1 = *((int *)v7);
    v8 = _ccall(v4, v5, (unsigned int)v6, 0);
    *((unsigned int **)v8) = &v1;
    sub_4032b0();
    v3 = 0;
    sub_403320();
    v3 = 1;
    sub_474652();
    sub_474619();
    sub_4745fe(16);
    sub_4326ac(16);
    sub_41e050(0, 2);
    sub_41e68f();
    sub_41e222();
    sub_41fb35(0x48baf0);
    v9 = sub_47fa40(0, 0, 4);
    sub_41fc89(4, v9);
    sub_4192c5(4, v9);
    sub_47cae3(0);
    sub_47d1f1(4, 31, 0);
    sub_432385();
    sub_403340(120);
    sub_42c4e0(120);
    for (i = 0; i < 24; i += 1)
    {
        if (i == 22)
        {
            sub_403340(10);
            sub_42c4e0(10);
            sub_431504(i);
            sub_431e13(i);
            sub_403340(10);
            sub_42c4e0(10);
            sub_432546();
        }
        else
        {
            sub_403340(10);
            sub_42c4e0(10);
            sub_431504(i);
            sub_431e13(i);
        }
    }
    sub_431a3e(_INSERT(0, 0, a0));
    sub_41e050(1, 2);
    sub_41fb35(0x48baf0);
    v11 = sub_47fa40(0, 0, 4);
    sub_41fc89(6, v11);
    sub_4192c5(6, v11);
    sub_41e5db();
    sub_47cae3(0);
    sub_41e68f();
    sub_47e09b(0, 40, 640, 400, sub_47fa40(0, 0, 4));
    sub_41e5f6();
    sub_41e405();
    sub_403340(100);
    sub_42c4e0(100);
    sub_42c646(200);
    sub_474619();
    v3 = 0;
    sub_418f49();
    v3 = 4294967295;
    sub_4032d0();
    v13 = _ccall(v4, v5, (unsigned int)v6, 0);
    *((unsigned int *)v13) = v1;
    return;
}
