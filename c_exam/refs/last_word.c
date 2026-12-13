#include <unistd.h>
int main(int argc, char **argv)
{
    if (argc == 2)
    {
        char *s = argv[1];
        char *end = s;
        while (*end) end++;
        while (end > s && (*(end - 1) == ' ' || *(end - 1) == '\t')) end--;
        char *start = end;
        while (start > s && (*(start - 1) != ' ' && *(start - 1) != '\t')) start--;
        while (start < end) write(1, start++, 1);
    }
    write(1, "\n", 1);
    return 0;
}
