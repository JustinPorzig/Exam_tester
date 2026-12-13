#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 2)
    {
        char *s = argv[1]; int n = 0;
        while (s[n]) n++;
        while (n--) write(1, s + n, 1);
    }
    write(1, "\n", 1);
    return 0;
}
