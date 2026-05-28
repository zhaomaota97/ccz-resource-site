typedef struct struct_0 {
    char padding_0[3];
    char field_3;
} struct_0;

extern char g_4b4230;
extern HWND g_4b6a68;

struct_0 * sub_44e851(struct_0 *ptr)
{
    struct_0 *p;  // eax
    struct_0 *v8;  // eax
    unsigned int flag;  // [bp-0x1c]
    char v1;  // [bp-0x18]
    unsigned int j;  // [bp-0x14]
    unsigned int i;  // [bp-0x10]
    unsigned int v4;  // [bp-0xc]
    char v5;  // [bp-0x8]

    p = ptr;
    *((unsigned int *)&p[321].padding_0) = 0;
    for (*((char *)&i) = 0; (i & 255) < 2; *((char *)&i) = (char)i + 1)
    {
        if (ptr->padding_0[1])
            return ptr;
        sub_47eac4();
        if ((char)i == 1)
        {
            sub_44ac28(ptr, 1, ptr->padding_0[2] + 1, 1, 0);
            ptr[4].padding_0[0] = 2;
            sub_44c601();
            if (ptr->padding_0[1])
                return ptr;
            for (*((char *)&j) = 35; (j & 255) < 115; *((char *)&j) = (char)j + 1)
            {
                sub_43c7d6();
                sub_43c975();
            }
            sub_44df61(1);
            for (*((char *)&j) = 35; (j & 255) < 115; *((char *)&j) = (char)j + 1)
            {
                sub_43cddd();
            }
        }
        else if (!(char)i)
        {
            ptr[4].padding_0[0] = 1;
            sub_44c601();
            v8 = ptr->padding_0[1];
            if (v8)
                return v8;
        }
        sub_44da7a(-(0 < (i & 255)) + 1);
        flag = 0;
        v5 = 0;
        while (true)
        {
            p = ptr;
            if (p->padding_0[1] || v5 >= 115)
                break;
            sub_47eac4();
            v1 = -(0 < (i & 255)) & 35;
            *((char *)&v4) = (-(0 < (i & 255)) & 80) + 35;
            for (*((char *)&j) = v1; (j & 255) < (v4 & 255); *((char *)&j) = (char)j + 1)
            {
                if ((char)sub_418c90() == 2 && (sub_425ab0() & 255) == v5 && (char)sub_425ad0() != 7 && !sub_425af0(4) && !sub_425af0(2))
                {
                    if (!(g_4b4230 & 4))
                    {
                        sub_42b81b(0);
                        sub_43ad1c();
                        SendMessageA(g_4b6a68, 514, NULL, NULL);
                        if (sub_425af0(2))
                            sub_45b5fe(_INSERT(0, 0, j));
                    }
                    sub_44cc03();
                    if (!ptr->padding_0[1] && sub_425af0(2))
                    {
                        sub_43fcc9();
                        sub_44c601();
                    }
                    break;
                }
            }
            if (*((int *)&ptr[321].padding_0))
            {
                sub_44da7a(-(0 < (i & 255)) + 1);
                *((unsigned int *)&ptr[321].padding_0) = 0;
                v5 = 255;
            }
            v5 += 1;
        }
    }
    return p;
}
