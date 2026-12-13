#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 3)
    {
        unsigned char seen[256] = {0};
        for (int which = 1; which <= 2; which++)
        {
            char *s = argv[which];
            for (char *p = s; *p; p++)
            {
                unsigned char c = (unsigned char)*p;
                if (!seen[c]) { seen[c] = 1; write(1, &c, 1); }
            }
        }
    }
    write(1, "\n", 1);
    return 0;
}
