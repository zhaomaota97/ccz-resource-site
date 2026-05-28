typedef struct struct_0 {
    char field_0;
    char field_1;
    char field_2;
    char field_3;
    char field_4;
    char field_5;
    char padding_6[2];
    unsigned int field_8;
    char field_c;
    char field_d;
    char field_e;
    char field_f;
    char field_10;
    char field_11;
    char padding_12[1258];
    unsigned int field_4fc;
    unsigned int field_500;
    char padding_504[24];
    unsigned int field_51c;
} struct_0;

extern unsigned int g_48bae0;
extern unsigned int g_48bae4;
extern char g_496e21;
extern char g_496e22;
extern char g_4b4230;
extern char g_4b4234;
extern HWND g_4b5ff0;
extern HWND g_4b6a68;

void sub_44d427(struct_0 *ptr)
{
    unsigned long v9;  // ldt
    unsigned long v10;  // gdt
    int v24;  // ecx
    int v25;  // edx
    int v26;  // eax
    int v27;  // eax
    unsigned long v28;  // 4111
    unsigned short v11;  // fs
    unsigned long v12;  // 4129
    unsigned long v13;  // 4138
    int v14;  // edx
    int v16;  // eax
    unsigned int v0;  // [bp-0x130]
    char v1;  // [bp-0x12c]
    char v2;  // [bp-0x12b]
    unsigned int i;  // [bp-0x128]
    int v4;  // [bp-0x20], Other Possible Types: int (32 bits)[4]
    unsigned int v5;  // [bp-0x10]
    unsigned int v6;  // [bp-0xc]
    unsigned int v7;  // [bp-0x8]

    v7 = 4294967295;
    v6 = sub_485656;
    v12 = _ccall(v9, v10, (unsigned int)v11, 0);
    v5 = *((int *)v12);
    v13 = _ccall(v9, v10, (unsigned int)v11, 0);
    *((unsigned int **)v13) = &v5;
    sub_4032b0(ptr);
    v7 = 0;
    sub_449de6(0);
    sub_42b81b(14);
    sub_474619();
    sub_474652();
    sub_4746ca(4);
    if (IsWindowVisible(g_4b5ff0))
        sub_460b9e();
    sub_479bd9();
    v14 = _INSERT(0, 0, ptr->field_0);
    sub_42c410(v14);
    sub_449e52(v14);
    g_4b4234 = 0;
    ptr->field_5 = 0;
    ptr->field_1 = 0;
    ptr->field_2 = 0;
    ptr->field_10 = 0;
    ptr->field_8 = 0;
    ptr->field_c = 0;
    ptr->field_d = 0;
    ptr->field_e = 0;
    ptr->field_f = 0;
    ptr->field_4fc = 0;
    ptr->field_11 = g_496e21;
    ptr->field_4 = g_496e22;
    ptr->field_3 = sub_44f900();
    ptr->field_500 = 0;
    g_48bae4 = 65535;
    g_48bae0 = 65535;
    sub_47d340();
    sub_41e050(_INSERT(0, 0, ptr->field_0), 1);
    sub_41fb35(0x48baf0);
    v16 = sub_47fa40(0, 0, 4);
    sub_41fc89(4, v16);
    sub_4192c5(4, v16);
    sub_47e09b(0, 56, 640, 400, sub_47fa40(0, 0, 4));
    sub_40ed36(4);
    GetClientRect(g_4b6a68, &v4);
    *((unsigned int *)&(&v4)[4]) = *((unsigned int *)((void*)&v4 + 4)) + 56;
    sub_41ecf8(*((unsigned int *)&v4), *((unsigned int *)(&v4 + 4)), *((unsigned int *)(&v4 + 8)), *((unsigned int *)(&v4 + 12)), 64, 2, 24, sub_44f8f0(1));
    sub_41ecf8(*((unsigned int *)&v4), *((unsigned int *)(&v4 + 4)), *((unsigned int *)(&v4 + 8)), *((unsigned int *)(&v4 + 12)), 64, 1, 21, sub_44f8f0(1));
    sub_40ec84(18);
    sub_41e9b4(&v4, 32, 64, sub_44f8f0(1, 0, 0));
    sub_41e405();
    sub_44c2e3(_INSERT(0, 0, ptr->field_0));
    for (*((char *)&i) = 0; (i & 255) < 250; *((char *)&i) = (char)i + 1)
    {
        memset(&(&ptr->field_0)[5 * (i & 255) + 25], -1, 5);
    }
    sub_44c188();
    sub_455fdf();
    sub_47fd13(sub_47fa40(3200, 0, 4, 1600, 255));
    for (*((char *)&i) = 0; (i & 255) < 115; *((char *)&i) = (char)i + 1)
    {
        sub_442613(_INSERT(0, 0, i));
    }
    sub_44c36b();
    sub_403340(30);
    sub_42c4e0(30);
    sub_41e5c2();
    sub_451ab5(0, 56, 624, 384);
    sub_47bb9f(0, 56, 624, 384);
    if (((unsigned short)sub_42a910() & 0x4000))
        sub_47bc6b();
    g_4b4230 = 0;
    sub_41e5db();
    sub_4759bc(0);
    sub_44cc85();
    for (*((char *)&i) = 0; (i & 255) < 115; *((char *)&i) = (char)i + 1)
    {
        v0 = 4926544 + 36 * (i & 255);
        sub_406690(128);
        sub_418da0(30);
        if ((i & 255) < 35 && (char)sub_418c90() && !(char)sub_43fc1a())
            sub_442669(7);
    }
    for (*((char *)&i) = 0; (i & 255) < 115; *((char *)&i) = (char)i + 1)
    {
        if ((char)sub_418c90())
            sub_43fe2c();
    }
    sub_44c38b(&v1, 0);
    v24 = _INSERT(0, 0, v2);
    v25 = _INSERT(0, 0, v1);
    sub_45503f(v25, v24);
    sub_455719(v25, v24);
    sub_453b13();
    sub_41e5f6();
    sub_474652();
    sub_42b81b(0);
    UpdateWindow(g_4b6a68);
    sub_42c557(v25);
    ptr->field_51c = 0;
    v26 = sub_455e44();
    sub_455ea3(v26);
    v27 = sub_455e6b(v26);
    sub_455eca(v27);
    v7 = 4294967295;
    sub_4032d0(v27);
    v28 = _ccall(v9, v10, (unsigned int)v11, 0);
    *((unsigned int *)v28) = v5;
    return;
}
