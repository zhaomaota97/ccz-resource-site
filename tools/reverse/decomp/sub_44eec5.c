extern char g_4b4238;

int sub_44eec5(char *ptr, unsigned int a1, int a2)
{
    unsigned int v3;  // eax
    unsigned int v4;  // eax
    unsigned int v0;  // [bp-0xc]
    unsigned int i;  // [bp-0x8]

    for (; !ptr[1]; ptr[2] = ptr[2] + 1)
    {
        if (ptr[2] >= ptr[3])
        {
            sub_42f699(2, 0x48e220);
            v0 = 0;
            for (*((char *)&i) = 0; (i & 255) < 35; *((char *)&i) = (char)i + 1)
            {
                if (!sub_45f670())
                {
                    sub_441744(0, 0);
                    v0 = 1;
                }
            }
            if (!v0 && (char)sub_418c90() == 2)
                sub_441744(0, 0);
            ptr[1] = 3;
            break;
        }
        else
        {
            g_4b4238 = 0;
            if (!ptr[1] && !a2 && ptr[2])
                sub_449f91(255);
            if (!ptr[1])
            {
                sub_44ed93(a2);
                a2 = 0;
                if (ptr[1] == 5)
                {
                    sub_44a421();
                    sub_479bf1();
                    sub_476176(0);
                    sub_41e5c2(0);
                    sub_47b4f7();
                    sub_4764b8();
                    return _INSERT(ptr, 0, ptr[1]);
                }
            }
        }
    }
    v3 = sub_44ebfd();
    v4 = _INSERT(v3, 0, ptr[1]);
    return v4;
}
