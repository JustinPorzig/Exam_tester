#include <unistd.h>
#include <string.h>
int main(int argc, char **argv)
{
    if (argc == 4 && strlen(argv[2]) == 1 && strlen(argv[3]) == 1)
    {
        for (char *p = argv[1]; *p; p++)
        {
            char c = *p;
            if (c == argv[2][0]) c = argv[3][0];
            write(1, &c, 1);
        }
    }
    write(1, "\n", 1);
    return 0;
}
