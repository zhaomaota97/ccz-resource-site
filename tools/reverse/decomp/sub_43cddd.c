typedef struct struct_0 {
    unsigned int field_0;
    char field_4;
    char padding_5[1];
    char field_6;
    char field_7;
    char padding_8[8];
    unsigned int field_10;
    unsigned int field_14;
} struct_0;


unsigned int sub_43cddd(struct_0 *ptr)
{
    int v7;  // esi
    unsigned int v8;  // eax
    int v17;  // eax
    char v18;  // al
    char v19;  // al
    int v20;  // eax
    int v21;  // edx
    int v22;  // eax
    int v23;  // eax
    unsigned int v9;  // eax
    int v10;  // ecx
    unsigned int v11;  // eax
    unsigned int v12;  // eax
    unsigned int v13;  // eax
    char v14;  // al
    unsigned int v15;  // eax
    unsigned int v16;  // eax
    int v0;  // [bp-0x1c]
    int v1;  // [bp-0x18]
    int v2;  // [bp-0x14]
    char v3;  // [bp-0x10]
    int v4;  // [bp-0xc]
    int v5;  // [bp-0x8], Other Possible Types: unsigned int

    v4 = 0;
    v1 = 0;
    v0 = 0;
    v2 = 0;
    v5 = 0;
    v8 = sub_418c90(v7, ptr, (char *)(4856680 + 72 * ptr->field_0), 0, 0, 0) & 255;
    if (v8 != 2)
        return v8;
    v3 = sub_435991(&ptr->field_6);
    if (sub_4351c0(&ptr->field_6))
    {
        v9 = sub_40721b();
        v10 = _INSERT(0, 0, v3);
        v4 = v9 * sub_43d0b1(v10) / 100;
    }
    if (sub_407a09(18))
    {
        v11 = sub_40721b();
        v4 += v11 / (sub_407af2(18) & 255);
    }
    if (v4 > 0)
    {
        v12 = sub_40721b();
        if (ptr->field_10 + v4 > v12)
        {
            v13 = sub_40721b();
            v4 = v13 - ptr->field_10;
        }
    }
    if (sub_407a09(19))
    {
        v14 = sub_407af2(19);
        v1 = v14;
        v15 = sub_40724a(19);
        if (ptr->field_14 + v14 > v15)
        {
            v16 = sub_40724a();
            v1 = v16 - ptr->field_14;
        }
    }
    v17 = sub_43ff54();
    if (v17)
    {
        if (sub_407a09(21))
        {
            v18 = sub_407af2(21);
            v0 = v18 * (sub_4072bd(21) & 255) / 10;
        }
        if (sub_407a09(22))
        {
            v19 = sub_407af2(22);
            v2 = v19 * (sub_4072bd(22) & 255) / 10;
        }
        v17 = sub_407a09(23);
        if (v17)
        {
            v5 = sub_407af2(23) & 255;
            v17 = v5 * (sub_4072bd(23) & 255) / 10;
            v5 = v17;
        }
    }
    if (v4 > 0 || v1 > 0 || v0 > 0 || v2 > 0 || v5 > 0)
    {
        v20 = _INSERT(v17, 0, ptr->field_7);
        v21 = _INSERT(ptr, 0, ptr->field_6);
        sub_45503f(v21, v20);
        v22 = -(v1);
        v23 = _INSERT(v22, 0, ptr->field_4);
        sub_450984(v23, 255, -(v4), v22, v0, v2, v5, 1);
    }
    ptr->field_10 = ptr->field_10 + v4;
    ptr->field_14 = ptr->field_14 + v1;
    sub_408950((sub_406650(1) & 255) + v0);
    sub_4082d6(0, v2);
    return sub_4082d6(1, v5);
}
