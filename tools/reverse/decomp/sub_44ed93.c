typedef struct struct_0 {
    char padding_0[1];
    char field_1;
    char field_2;
    char padding_3[13];
    char field_10;
    char padding_11[1295];
    unsigned int field_520;
} struct_0;

struct_0 * sub_44ed93(struct_0 *ptr, unsigned int a1, int a2)
{
    struct_0 *v1;  // eax
    unsigned int i;  // [bp-0x8]

    sub_449eca(ptr);
    sub_44ac28(ptr->field_2 + 1, 0, a2);
    if (!a2)
    {
        ptr->field_10 = 0;
        v1 = sub_44c601();
        if (ptr->field_1)
            return v1;
        for (*((char *)&i) = 0; (i & 255) < 35; *((char *)&i) = (char)i + 1)
        {
            sub_43c7d6();
            sub_43c975();
        }
        sub_44df61(0);
        for (*((char *)&i) = 0; (i & 255) < 35; *((char *)&i) = (char)i + 1)
        {
            sub_43cddd();
        }
    }
    ptr->field_520 = 1;
    sub_449de6(1);
    sub_44e0d9();
    ptr->field_520 = 0;
    sub_449de6(0);
    if (ptr->field_1)
        return ptr;
    return sub_44e851();
}
