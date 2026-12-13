#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 2)
    {
        char *s = argv[1];
        int in_word = 0, started = 0;
        for (; *s; s++)
        {
            if (*s == ' ' || *s == '\t')
                in_word = 0;
            else
            {
                if (in_word == 0 && started)
                    write(1, "   ", 3);
                write(1, s, 1);
                in_word = 1;
                started = 1;
            }
        }
    }
    write(1, "\n", 1);
    return 0;
}
