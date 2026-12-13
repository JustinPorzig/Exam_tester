#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 3)
    {
        char *s1 = argv[1], *s2 = argv[2];
        char *p = s2;
        int ok = 1;
        for (char *q = s1; *q; q++)
        {
            while (*p && *p != *q) p++;
            if (!*p) { ok = 0; break; }
            p++;
        }
        if (ok) write(1, s1, __builtin_strlen(s1));
    }
    write(1, "\n", 1);
    return 0;
}
