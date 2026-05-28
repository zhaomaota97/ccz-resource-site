typedef struct struct_0 {
    int field_0;
    char padding_4[20];
    char field_18;
    char field_19;
    char field_1a;
    char field_1b;
    char field_1c;
    char field_1d;
} struct_0;

struct_0 * sub_43c975(struct_0 *ptr)
{
    struct_0 *v3;  // eax
    struct_0 *v4;  // eax
    struct_0 *v5;  // eax
    struct_0 *v6;  // eax
    unsigned int v0;  // [bp-0xc]
    unsigned int v1;  // [bp-0x8]

    v3 = sub_418c90(ptr) & 255;
    if (v3 != 0x2)
        return v3;
    *((char *)&v0) = sub_43c738(0);
    *((char *)&v1) = sub_43c738(1);
    if (ptr->field_18 >= 5)
    {
        ptr->field_18 = ptr->field_18 - 1;
    }
    else if (ptr->field_18 <= 1)
    {
        ptr->field_18 = ptr->field_18 + 1;
    }
    else if (ptr->field_18 == 4 && sub_47fb32(v0 & 255))
    {
        sub_45aa5c(ptr->field_0, 0, 3, 1);
    }
    else if (ptr->field_18 == 2 && sub_47fb32(v1 & 255))
    {
        sub_45aa5c(ptr->field_0, 0, 3, 1);
    }
    if (ptr->field_19 >= 5)
    {
        ptr->field_19 = ptr->field_19 - 1;
    }
    else if (ptr->field_19 <= 1)
    {
        ptr->field_19 = ptr->field_19 + 1;
    }
    else if (ptr->field_19 == 4 && sub_47fb32(v0 & 255))
    {
        sub_45aa5c(ptr->field_0, 1, 3, 1);
    }
    else if (ptr->field_19 == 2 && sub_47fb32(v1 & 255))
    {
        sub_45aa5c(ptr->field_0, 1, 3, 1);
    }
    if (ptr->field_1a >= 5)
    {
        ptr->field_1a = ptr->field_1a - 1;
    }
    else if (ptr->field_1a <= 1)
    {
        ptr->field_1a = ptr->field_1a + 1;
    }
    else if (ptr->field_1a == 4 && sub_47fb32(v0 & 255))
    {
        sub_45aa5c(ptr->field_0, 2, 3, 1);
    }
    else if (ptr->field_1a == 2 && sub_47fb32(v1 & 255))
    {
        sub_45aa5c(ptr->field_0, 2, 3, 1);
    }
    if (ptr->field_1b >= 5)
    {
        ptr->field_1b = ptr->field_1b - 1;
    }
    else if (ptr->field_1b <= 1)
    {
        ptr->field_1b = ptr->field_1b + 1;
    }
    else if (ptr->field_1b == 4 && sub_47fb32(v0 & 255))
    {
        sub_45aa5c(ptr->field_0, 3, 3, 1);
    }
    else if (ptr->field_1b == 2 && sub_47fb32(v1 & 255))
    {
        sub_45aa5c(ptr->field_0, 3, 3, 1);
    }
    if (ptr->field_1c >= 5)
    {
        ptr->field_1c = ptr->field_1c - 1;
    }
    else if (ptr->field_1c <= 1)
    {
        ptr->field_1c = ptr->field_1c + 1;
    }
    else if (ptr->field_1c == 4 && sub_47fb32(v0 & 255))
    {
        sub_45aa5c(ptr->field_0, 4, 3, 1);
    }
    else if (ptr->field_1c == 2 && sub_47fb32(v1 & 255))
    {
        sub_45aa5c(ptr->field_0, 4, 3, 1);
    }
    if (ptr->field_1d >= 5)
    {
        ptr->field_1d = ptr->field_1d - 1;
        return ptr;
    }
    else if (ptr->field_1d <= 1)
    {
        v4 = _INSERT(ptr, 0, ptr->field_1d + 1);
        ptr->field_1d = ptr->field_1d + 1;
        return v4;
    }
    else
    {
        v5 = ptr->field_1d;
        if (v5 == 0x4)
        {
            v5 = sub_47fb32(v0 & 255);
            if (v5)
                return sub_45aa5c(ptr->field_0, 5, 3, 1);
        }
        if (ptr->field_1d != 2)
            return v5;
        v6 = sub_47fb32(v1 & 255);
        if (!v6)
            return v6;
        return sub_45aa5c(ptr->field_0, 5, 3, 1);
    }
}
