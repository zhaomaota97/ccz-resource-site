typedef struct struct_0 {
    int field_0;
    char field_4;
    char padding_5[1];
    char field_6;
    char field_7;
    char field_8;
} struct_0;

extern unsigned int g_4b2c1c;
extern char g_4b2c24;
extern char g_4b2c28;
extern char g_4b2c38;
extern char g_4b2c44;
extern unsigned int g_4b420c;

unsigned int sub_43ad1c(struct_0 *ptr)
{
    unsigned int v7;  // eax
    unsigned int v8;  // eax
    int v17;  // eax
    int v18;  // edx
    unsigned int v24;  // eax
    int v25;  // eax
    unsigned int v9;  // eax
    unsigned int v27;  // eax
    unsigned int v29;  // eax
    int v30;  // ecx
    int v31;  // eax
    int v32;  // eax
    unsigned int v33;  // eax
    struct_0 *v34;  // edx
    int v35;  // eax
    int v36;  // edx
    unsigned int v10;  // eax
    struct_0 *v37;  // ecx
    int v38;  // edx
    int v39;  // ecx
    unsigned int v40;  // eax
    int v41;  // eax
    int v42;  // eax
    int v45;  // edx
    int v46;  // eax
    unsigned int flag;  // eax
    int v48;  // edx
    int v49;  // eax
    int v50;  // eax
    char v51;  // al
    int v54;  // ecx
    int v55;  // edx
    unsigned int v56;  // eax
    struct_0 *v12;  // eax
    int v57;  // eax
    unsigned int v58;  // eax
    unsigned int v59;  // eax
    int v13;  // ecx
    int v14;  // eax
    unsigned int choice;  // eax
    struct_0 *v16;  // edx
    unsigned int v0;  // [bp-0x1c]
    char v1;  // [bp-0x14]
    char v2;  // [bp-0x10]
    char v3;  // [bp-0xf]
    char v4;  // [bp-0xc]
    char v5;  // [bp-0x8], Other Possible Types: unsigned int

    v5 = 255;
    v0 = (!sub_425af0(128) ? sub_43f74f() & 255 : 100);
    v4 = v0;
    sub_45f710();
    g_4b2c38 = 255;
    g_4b2c1c = 0;
    sub_45f650(ptr->field_0);
    if (ptr->field_8 != 255 && (char)sub_418c90() != 2)
    {
        ptr->field_8 = 255;
        sub_442669(1);
    }
    v7 = sub_418c90() & 255;
    if (v7 != 2)
        return v7;
    v8 = sub_425af0(2);
    if (v8)
        return v8;
    v9 = sub_4066e0(8);
    if (v9)
        return v9;
    sub_43a28a(255);
    if ((g_4b2c24 & 1) && !sub_425af0(128) && ptr->field_4 != 35)
    {
        if (sub_406710())
        {
            v10 = sub_4065a0(sub_403360());
        }
        else
        {
            v10 = sub_418c90() & 255;
            if (v10 == 2)
                v10 = sub_4065a0(sub_403360());
            else
                v2 = _INSERT(v2 CONCAT 0, 0, 255);
        }
        if (v2 != 255)
        {
            sub_438178(&v2, 10, _INSERT(0, 0, ptr->field_4));
            v12 = ptr;
            v13 = _INSERT(0, 0, v12->field_7);
            v14 = _INSERT(v12, 0, ptr->field_6);
            choice = sub_438308(&v2, 255, 2, v14, v13, 1) & 255;
            if (choice != 1)
            {
                v16 = ptr;
                v17 = _INSERT(choice, 0, v16->field_7);
                v18 = _INSERT(v16, 0, ptr->field_6);
                if ((char)sub_438308(&v2, 255, 2, v18, v17, 0) != 255)
                {
                    sub_437e2e(&v2, &ptr->field_6, _INSERT(0, 0, v4), 1);
                    sub_438308(&ptr->field_6, _INSERT(0, 0, v4), 4, 255, 255, 1);
                }
                else
                {
                    sub_43a7c9(v4);
                }
            }
            else
            {
                sub_437e2e(&v2, &ptr->field_6, _INSERT(0, 0, v4), 1);
                sub_438308(&ptr->field_6, _INSERT(0, 0, v4), 4, 255, 255, 1);
            }
        }
        else
        {
            sub_43a7c9(_INSERT(v10, 0, v4));
        }
        sub_43a956();
    }
    else
    {
        v24 = sub_425ad0() & 255;
        switch (v24)
        {
        case 0: case 4:
            if (ptr->field_8 != 255)
            {
                v25 = sub_403360();
                sub_4065a0(v25);
                if (!(char)sub_425ad0(v25) || (char)sub_425ad0() == 4)
                    sub_4065a0(sub_43b490(&v1));
            }
            else
            {
                sub_4065a0(ptr + 1);
            }
            v27 = sub_425af0(128);
            if (!v27)
            {
                v29 = sub_438308(&ptr->field_6, _INSERT(0, 0, v4), 8, 255, 255, 1);
                v5 = _INSERT(v5 CONCAT 0, 0, v29);
                if (ptr->field_8 != 255 && !((v29 = v5 & 255, v29 != (unsigned int)ptr->field_8)))
                {
                    v30 = _INSERT(ptr, 0, ptr->field_4);
                    v31 = _INSERT(sub_438178(&v2, 20, v30), 0, v4);
                    sub_438308(&ptr->field_6, v31, 4, 255, 255, 1);
                }
                else
                {
                    v32 = _INSERT(v29, 0, ptr->field_4);
                    v33 = sub_438178(&v2, 10, v32);
                    v34 = ptr;
                    v35 = _INSERT(v33, 0, v34->field_7);
                    v36 = _INSERT(v34, 0, ptr->field_6);
                    if ((char)sub_438308(&v2, 255, 2, v36, v35, 1) != 1)
                    {
                        v37 = ptr;
                        v38 = _INSERT(0, 0, v37->field_7);
                        v39 = _INSERT(v37, 0, ptr->field_6);
                        v40 = sub_438308(&v2, 255, 2, v39, v38, 0) & 255;
                        if (v40 != 255)
                        {
                            v41 = _INSERT(v40, 0, v4);
                            v42 = _INSERT(sub_437e2e(&v2, &ptr->field_6, v41, 1), 0, v4);
                            sub_438308(&ptr->field_6, v42, 4, 255, 255, 1);
                        }
                        else
                        {
                            sub_43a7c9(_INSERT(0, 0, v4));
                        }
                    }
                    else
                    {
                        sub_438308(&ptr->field_6, _INSERT(sub_437e2e(&v2, &ptr->field_6, v4, 1), 0, v4), 4, 255, 255, 1);
                    }
                }
            }
            else
            {
                v45 = _INSERT(0, 0, v3);
                v46 = _INSERT(v27, 0, v2);
                flag = sub_438308(&ptr->field_6, 255, 2, v46, v45, 1) & 255;
                if (flag != 1)
                {
                    v48 = _INSERT(0, 0, v3);
                    v49 = _INSERT(flag, 0, v2);
                    if ((char)sub_438308(&ptr->field_6, 255, 2, v49, v48, 0))
                    {
                        sub_4065a0(&v2);
                    }
                    else
                    {
                        sub_4065a0(&ptr->field_6);
                        sub_4065a0(&ptr->field_6);
                    }
                }
                else
                {
                    sub_4065a0(&v2);
                }
            }
            break;
        case 1:
            sub_43a7c9(_INSERT(v24, 0, v4));
            break;
        case 2:
            sub_438308(&ptr->field_6, 0, 4, 255, 255, 1);
            sub_4065a0(&ptr->field_6);
        case 3:
            v50 = _INSERT(v24, 0, v4);
            v51 = sub_438308(&ptr->field_6, v50, 8, 255, 255, 1);
            v5 = _INSERT(v5 CONCAT 0, 0, v51);
            if ((char)v5 != 255)
                sub_438308(&ptr->field_6, _INSERT(v51, 0, v4), 4, 255, 255, 1);
            else
                sub_4065a0(&ptr->field_6);
            break;
        }
        sub_43a956();
    }
    sub_440252();
    if (!sub_425af0(128) && (char)sub_425ad0() != 4)
    {
        if (g_4b2c44 == 255)
        {
            sub_43aafb();
        }
        else
        {
            v54 = _INSERT(0, 0, g_4b2c44);
            v55 = _INSERT(0, 0, g_4b2c28);
            v56 = sub_441488(2, v55, v54);
            v57 = _INSERT(v56, 0, g_4b2c44);
            sub_43dc99(v57);
            if (g_4b2c44 == 57)
                g_4b420c = 1;
        }
    }
    v58 = sub_425af0(128);
    if (v58)
        return v58;
    v59 = sub_425af0(4);
    if (!v59)
        return v59;
    return sub_442718(2);
}
