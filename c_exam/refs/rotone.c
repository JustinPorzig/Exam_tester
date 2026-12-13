#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 2)
    {
        for (char *s = argv[1]; *s; s++)
        {
            char c = *s;
            if (c == 'z') c = 'a'; else if (c == 'Z') c = 'A';
            else if ((c >= 'a' && c <= 'y') || (c >= 'A' && c <= 'Y')) c++;
            write(1, &c, 1);
        }
    }
    write(1, "\n", 1);
    return 0;
}
