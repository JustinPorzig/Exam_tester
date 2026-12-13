#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 2)
    {
        for (char *s = argv[1]; *s; s++)
        {
            char c = *s;
            if (c >= 'a' && c <= 'm') c += 13;
            else if (c >= 'n' && c <= 'z') c -= 13;
            else if (c >= 'A' && c <= 'M') c += 13;
            else if (c >= 'N' && c <= 'Z') c -= 13;
            write(1, &c, 1);
        }
    }
    write(1, "\n", 1);
    return 0;
}
