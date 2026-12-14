#include <unistd.h>
int main(int argc, char **argv)
{
    for (int i = 1; i < argc; i++)
    {
        char *s = argv[i];
        int at_start = 1;
        for (char *p = s; ; p++)
        {
            char c = *p;
            if (c == 0) break;
            if (c == ' ' || c == '\t')
                at_start = 1;
            else
            {
                if (at_start)
                {
                    if (c >= 'a' && c <= 'z') c -= 32;
                    at_start = 0;
                }
                else if (c >= 'A' && c <= 'Z')
                    c += 32;
            }
            write(1, &c, 1);
        }
        write(1, "\n", 1);
    }
    if (argc == 1) write(1, "\n", 1);
    return 0;
}
