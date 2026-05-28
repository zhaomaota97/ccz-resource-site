unsigned int sub_43c7d6(int *a0)
{
    unsigned int v3;  // eax
    unsigned int v4;  // eax
    int v5;  // eax
    int v6;  // ecx
    unsigned int v7;  // eax
    unsigned int v8;  // eax
    unsigned int v0;  // [bp-0x10]
    unsigned int v1;  // [bp-0x8]

    v3 = sub_418c90() & 255;
    if (v3 != 2)
        return v3;
    if ((char)sub_41e030() && sub_43d108())
        return sub_45aa5c(*(a0), 6, 158, 1);
    *((char *)&v1) = sub_43c738(1);
    if (sub_4066e0(2) && sub_47fb32(v1 & 255))
        sub_45aa5c(*(a0), 6, 130, 1);
    if (sub_4066e0(4) && sub_47fb32(v1 & 255))
        sub_45aa5c(*(a0), 6, 132, 1);
    v4 = sub_4066e0(8);
    if (v4)
    {
        if ((char)v1 != 100)
        {
            v5 = _INSERT(v4, 0, v1);
            if ((sub_47fad0(v5, 15) & 255) < 10)
            {
                v0 = 10;
            }
            else
            {
                v6 = _INSERT(0, 0, v1);
                v0 = sub_47fad0(v6, 15) & 255;
            }
            if (!sub_47fb32(v0))
                goto LABEL_43c934;
        }
        sub_45aa5c(*(a0), 6, 136, 1);
    }
LABEL_43c934:
    v7 = sub_4066e0(16);
    if (!v7)
        return v7;
    v8 = sub_47fb32(v1 & 255);
    if (!v8)
        return v8;
    return sub_45aa5c(*(a0), 6, 144, 1);
}
