char [6] sub_44e0d9(char *ptr)
{
    char v0;  // [bp-0x28]
    unsigned int choice;  // [bp-0x20]
    char v2;  // [bp-0x18]
    unsigned int i;  // [bp-0x14]
    unsigned int flag;  // [bp-0x10]
    char v5;  // [bp-0x8]
    char v6;  // [bp-0x7]

    v2 = 255;
    v0 = 255;
    sub_45f710(ptr);
    flag = 1;
    choice = 0;
    if (ptr[1])
        return ptr;
    for (i = 0; i < 35 && !ptr[1]; i += 1)
    {
        if (!sub_425af0(128) && (char)sub_425ad0() == 7 && (char)sub_418c90() == 2)
            flag = 0;
    }
    sub_45503f(_INSERT(0, 0, v5), _INSERT(sub_44c38b(&v5, 1), 0, v6));
    ptr[5] = 0;
    sub_4759bc(1);
    sub_42b81b(0);
    return ASave();
}
