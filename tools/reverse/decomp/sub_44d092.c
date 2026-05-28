typedef struct struct_0 {
    char field_0;
    char field_1;
    char padding_2[14];
    char field_10;
    char padding_11[1263];
    unsigned int field_500;
} struct_0;

extern char g_48baec;
extern char g_4b4230;
extern char g_4b4234;
extern HWND g_4b6a68;

char sub_44d092(struct_0 *ptr)
{
    unsigned long v9;  // ldt
    unsigned long v10;  // gdt
    int v21;  // eax
    int v22;  // ecx
    unsigned long v24;  // 4115
    unsigned short v11;  // fs
    unsigned long v12;  // 4129
    unsigned long v13;  // 4138
    int v15;  // eax
    char flag;  // [bp-0x130]
    unsigned int i;  // [bp-0x12c]
    char v2;  // [bp-0x24]
    char v3;  // [bp-0x23]
    int v4[4];  // [bp-0x20]
    unsigned int v5;  // [bp-0x10]
    unsigned int v6;  // [bp-0xc]
    unsigned int v7;  // [bp-0x8]

    v7 = 4294967295;
    v6 = sub_485640;
    v12 = _ccall(v9, v10, (unsigned int)v11, 0);
    v5 = *((int *)v12);
    v13 = _ccall(v9, v10, (unsigned int)v11, 0);
    *((unsigned int **)v13) = &v5;
    sub_4032b0(ptr);
    v7 = 0;
    ptr->field_1 = 0;
    sub_449de6(0);
    sub_42b81b(14);
    sub_474619();
    sub_474652();
    sub_4746ca(4);
    sub_479bd9(4);
    sub_449e52();
    g_4b4234 = 0;
    ptr->field_10 = 0;
    ptr->field_500 = 0;
    sub_47d340();
    sub_41e050(_INSERT(0, 0, ptr->field_0), 1);
    sub_41fb35(0x48baf0);
    v15 = sub_47fa40(0, 0, 4);
    sub_41fc89(4, v15);
    sub_4192c5(4, v15);
    sub_47e09b(0, 56, 640, 400, sub_47fa40(0, 0, 4));
    sub_40ed36(4);
    GetClientRect(g_4b6a68, &v4);
    v4[1] = *((unsigned int *)((void*)&v4 + 4)) + 56;
    sub_41ecf8(*((unsigned int *)&v4), *((unsigned int *)((void*)&v4 + 4)), *((unsigned int *)((void*)&v4 + 8)), *((unsigned int *)((void*)&v4 + 12)), 64, 2, 24, sub_44f8f0(1));
    sub_41ecf8(*((unsigned int *)&v4), *((unsigned int *)((void*)&v4 + 4)), *((unsigned int *)((void*)&v4 + 8)), *((unsigned int *)((void*)&v4 + 12)), 64, 1, 21, sub_44f8f0(1));
    sub_40ec84(18);
    sub_41e9b4(&v4, 32, 64, sub_44f8f0(1, 0, 0));
    sub_41e405();
    if (ptr->field_0 != *((int *)&g_48baec))
        sub_44c2e3(_INSERT(ptr, 0, ptr->field_0));
    sub_44c36b();
    sub_44c188();
    sub_41e5c2();
    sub_451ab5(0, 56, 624, 384);
    sub_47bb9f(0, 56, 624, 384);
    if (((unsigned short)sub_42a910() & 0x4000))
        sub_47bc6b();
    g_4b4230 = 0;
    for (i = 0; i < 115; i += 1)
    {
        if ((char)sub_418c90())
            sub_43fe2c();
    }
    sub_41e5db();
    sub_4759bc(0);
    v21 = _INSERT(sub_44c38b(&v2, 1), 0, v3);
    v22 = _INSERT(0, 0, v2);
    sub_45503f(v22, v21);
    sub_455719(v22, v21);
    sub_453b13();
    sub_41e5f6();
    sub_41e405();
    sub_42c557();
    sub_474652();
    sub_4745fe(sub_41c2b0() & 255);
    sub_403340(5);
    sub_42c4e0(5);
    sub_42b81b(0);
    SetActiveWindow(g_4b6a68);
    UpdateWindow(g_4b6a68);
    flag = 0;
    v7 = 4294967295;
    sub_4032d0(5);
    v24 = _ccall(v9, v10, (unsigned int)v11, 0);
    *((unsigned int *)v24) = v5;
    return flag;
}
