typedef struct struct_0 {
    char padding_0[1288];
    char field_508;
    char field_509;
    char padding_50a[2];
    int field_50c;
    int field_510;
    int field_514;
    int field_518;
    unsigned int field_51c;
} struct_0;

int sub_44a6db(struct_0 *ptr)
{
    unsigned int v2;  // eax
    unsigned int v3;  // eax
    unsigned int v4;  // eax
    unsigned int v5;  // eax
    char v0;  // [bp+0x0]

    sub_47cae3(3, ptr, &v0);
    sub_47d1ca(7);
    if (ptr->field_51c)
    {
        sub_4611fa(ptr->field_50c, ptr->field_510, ptr->field_514, ptr->field_518, 1);
        ptr->field_51c = 0;
    }
    if (ptr->field_51c)
        return sub_47cae3(0);
    v2 = sub_455da8();
    ptr->field_50c = (int)(v2 * 6 / 48) + ptr->field_508;
    v3 = sub_455dcf();
    ptr->field_510 = (int)(v3 * 6 / 48) + ptr->field_509;
    v4 = sub_455e44();
    ptr->field_514 = ptr->field_50c + (int)(v4 * 6 / 48) - 1;
    v5 = sub_455e6b();
    ptr->field_518 = ptr->field_510 + (int)(v5 * 6 / 48) - 1;
    sub_4611fa(ptr->field_50c, ptr->field_510, ptr->field_514, ptr->field_518, 0);
    ptr->field_51c = 1;
    return sub_47cae3(0);
}
