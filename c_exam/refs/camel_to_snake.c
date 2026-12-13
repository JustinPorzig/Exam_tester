#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 2)
        for (char *s = argv[1]; *s; s++)
        {
            char c = *s;
            if (c >= 'A' && c <= 'Z') { if (s != argv[1]) write(1, "_", 1); c += 32; }
            write(1, &c, 1);
        }
    write(1, "\n", 1);
    return 0;
}
