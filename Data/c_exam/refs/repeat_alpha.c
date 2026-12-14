#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 2)
    {
        for (char *s = argv[1]; *s; s++)
        {
            char c = *s; int n = 1;
            if (c >= 'a' && c <= 'z') n = c - 'a' + 1;
            else if (c >= 'A' && c <= 'Z') n = c - 'A' + 1;
            for (int i = 0; i < n; i++) write(1, &c, 1);
        }
    }
    write(1, "\n", 1);
    return 0;
}
