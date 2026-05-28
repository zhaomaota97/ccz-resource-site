typedef struct struct_0 {
    char padding_0[1];
    char field_1;
    char padding_2[1306];
    unsigned int field_51c;
} struct_0;

extern int g_497738;
extern char g_4aab94;
extern HWND g_4b5fd8;

int sub_44f053(struct_0 *ptr)
{
    int v0;  // [bp-0x10]
    char v1;  // [bp+0x0]

    if (g_497738)
        sub_44d092(ptr, g_497738, &v1);
    else
        sub_44d427(ptr, g_497738, &v1);
    g_4aab94 = 0;
    g_497738 = 0;
    sub_44a3f6();
    sub_44a971();
    if (!ptr->field_1 && !g_497738)
    {
        while (sub_44f7b0())
        {
            sub_4180c1(0);
            sub_47eac4(0);
        }
    }
    sub_449ef0();
    sub_44a2fc();
    sub_449eca();
    sub_449ea4();
    sub_476176(1);
    if (((unsigned short)sub_42a910(1) & 0x8000))
    {
        sub_44a88a();
        ShowWindow(g_4b5fd8, SW_SHOWNA);
        ptr->field_51c = 0;
        sub_44a6db(1, v0);
    }
    sub_44eec5(g_497738);
    return _INSERT(ptr, 0, ptr->field_1);
}
