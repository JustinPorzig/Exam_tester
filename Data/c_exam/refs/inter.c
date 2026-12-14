#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 3)
    {
        char *s1 = argv[1], *s2 = argv[2];
        unsigned char seen[256] = {0};
        for (char *p = s1; *p; p++)
        {
            unsigned char c = (unsigned char)*p;
            int in2 = 0;
            for (char *q = s2; *q; q++) if ((unsigned char)*q == c) { in2 = 1; break; }
            if (in2 && !seen[c]) { seen[c] = 1; write(1, &c, 1); }
        }
    }
    write(1, "\n", 1);
    return 0;
}
