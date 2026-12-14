#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 2)
    {
        int up = 0;
        for (char *s = argv[1]; *s; s++)
        {
            char c = *s;
            if (c == '_') { up = 1; continue; }
            if (up) { if (c >= 'a' && c <= 'z') c -= 32; up = 0; }
            write(1, &c, 1);
        }
    }
    write(1, "\n", 1);
    return 0;
}
