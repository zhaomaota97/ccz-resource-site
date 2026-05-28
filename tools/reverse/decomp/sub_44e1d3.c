extern char g_4b4234;
extern char g_4b6a68;
extern HWND g_4b7508;

int sub_44e1d3(void)
{
    int v14;  // eax
    HWND v16;  // eax
    int v0;  // [bp+0x0]
    unsigned int ptr;  // [bp+0xfffcc]
    unsigned int i;  // [bp+0xfffd0]
    char v4;  // [bp+0xfffd4]
    char v5;  // [bp+0xfffd8]
    char v6;  // [bp+0xfffdc]
    unsigned int v7;  // [bp+0xfffe5]
    unsigned int v8;  // [bp+0xfffe8]
    unsigned int v9;  // [bp+0xfffec]
    unsigned int v10;  // [bp+0xffff0], Other Possible Types: char
    unsigned int v11;  // [bp+0xffff4]
    unsigned int v12;  // [bp+0xffff8]
    unsigned int v13;  // [bp+0xffffc]

    sub_47eac4();
    v11 = 0;
    while (true)
    {
        if (!v12)
        {
            sub_47eac4();
            sub_453ea8();
            v9 = sub_454709();
            if (sub_42f7f0() && !v9 && !*((char *)(ptr + 1)))
            {
                sub_42c4cb(4);
                sub_406730();
                sub_453b13();
            }
            v14 = sub_454003();
            sub_4065a0(v14);
            v6 = sub_435884(vvar_217{r28|4b} - 32);
            if ((char)*((int *)&v6) != 255 && (v10 & 255) != (*((int *)&v6) & 255))
            {
                if (sub_453e97())
                {
                    sub_453e32();
                    v10 = 255;
                }
                if ((char)*((int *)&v6) != 255 && (char)sub_418c90() == 2 && !g_4b4234)
                {
                    v10 = v6;
                    sub_44049e();
                    if (IsWindowVisible(g_4b7508))
                        sub_479795(sub_45f670());
                }
            }
            if ((char)*((int *)&v6) == 255 && (!*((int *)(ptr + 0x500)) || (char)v7 != 255 || (v16 = GetActiveWindow(), *((int *)&g_4b6a68) != GetActiveWindow())))
            {
                v10 = 255;
                if (sub_453e97())
                {
                    sub_453e32();
                    *((unsigned int *)(ptr + 0x500)) = 0;
                }
            }
            sub_47eac4();
            if (sub_42c56b() == 1 && !g_4b4234)
            {
                sub_449de6(0);
                sub_47467a(0, 1);
                if ((char)v10 != 255 && (v10 & 255) < 115)
                {
                    v8 = sub_43dde3();
                    SendMessageA(*((int *)&g_4b6a68), 514, NULL, NULL);
                    sub_45f650(sub_45f670(0, 1, v14, v0));
                    sub_45b5fe(_INSERT(0, 0, v10));
                    v10 = 255;
                    SendMessageA(*((int *)&g_4b6a68), 514, NULL, NULL);
                }
                else if ((char)v10 == 255)
                {
                    sub_45576d(vvar_217{r28|4b} - 32, 1);
                    sub_47467a(1, 1);
                }
                sub_449de6(1);
            }
            v13 = sub_44f9a0() & 255;
            if (v13 == 7)
            {
                sub_40be20(0);
                if (sub_44e706(0))
                    sub_40be20(6);
                *((unsigned int *)(ptr + 0x500)) = 1;
            }
            if (sub_42c56b() == 2)
            {
                v5 = sub_435884(vvar_217{r28|4b} - 32);
                if ((char)*((int *)&v5) != 255)
                {
                    sub_479795(sub_45f670());
                    SetActiveWindow(g_4b7508);
                }
                else
                {
                    sub_40be20(6);
                }
            }
            if ((char)sub_44f9a0() == 6)
            {
                if ((char)v10 != 255)
                {
                    sub_453e32();
                    v10 = 255;
                }
                sub_449de6(0);
                sub_45461c();
                v12 = sub_42f699(1, 0x48e120);
                sub_40be20(0);
                sub_449de6(1);
            }
            if ((char)sub_44f9a0() != 5)
            {
                if (*((int *)((char *)&v7 + 3)))
                {
                    sub_449de6(0);
                    sub_44cc03();
                    if (!*((char *)(ptr + 1)))
                        sub_44c601();
                    if (!*((char *)(ptr + 1)))
                    {
                        v4 = 0;
                        for (i = 0; i < 35; i += 1)
                        {
                            if (!sub_425af0(2) && !sub_4066e0(8) && (char)sub_418c90() == 2 && (char)sub_425ad0() == 7)
                                v4 += 1;
                        }
                        if (!(char)*((int *)&v4))
                        {
                            sub_45461c();
                            v12 = sub_42f699(1, 0x48e120);
                        }
                        v8 = 0;
                        sub_449de6(1);
                    }
                }
                v11 += 1;
            }
        }
    }
}
