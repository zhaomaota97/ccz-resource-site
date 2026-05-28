extern char g_4aab94;
extern unsigned int g_4abf9c;

unsigned int sub_42c223(void)
{
    unsigned int v0;  // [bp-0x18]
    unsigned int v1;  // [bp-0x10]
    unsigned int v2;  // [bp-0xc]
    unsigned int flag;  // [bp-0x8]

    do
    {
        sub_42c430();
        v1 = 0;
        sub_42b81b(0);
        *((char *)&v2) = sub_40b8b0();
        sub_4759bc(0);
        if ((char)v2 != 3)
        {
            if (!sub_40be40())
            {
                sub_475e67(1);
                sub_476870(1);
                sub_476715(sub_418c30());
            }
            sub_476882();
        }
        switch (v2 & 255)
        {
        case 0:
            v1 = sub_40bdd7();
            break;
        case 1:
            v1 = sub_433310();
            break;
        case 2:
            v1 = sub_4298b6() & 65535;
            break;
        case 3:
            g_4abf9c = 0;
            flag = 0;
            while (true)
            {
                sub_47fb05(GetTickCount() % 2147483647);
                v0 = sub_44f053() & 255;
                switch (sub_44f053() & 255)
                {
                case 1:
                    flag = 1;
                    sub_40be20(0);
                    break;
                case 3:
                    v1 |= 32;
                    break;
                case 4:
                    v1 |= 64;
                    break;
                case 5:
                    sub_47b4f7();
                    *((char *)&v1) = (char)v1 | 8;
                    break;
                default:
                    sub_4759bc(0);
                    break;
                }
                if (flag != 1)
                    break;
                flag = 0;
            }
            sub_417980();
            break;
        case 4:
            g_4abf9c = 0;
            g_4aab94 = 0;
            sub_40bba8();
        }
    } while (!((char)v1 & 108));
    sub_475e67(0);
    return v1;
}
