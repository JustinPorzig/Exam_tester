#include <unistd.h>
#include <stdio.h>
static void pnum(int n)
{
    char buf[12]; int i = 0;
    if (n == 0) { write(1, "0", 1); return; }
    unsigned u = n < 0 ? (unsigned)(-n) : (unsigned)n;
    char tmp[12]; int t = 0;
    while (u) { tmp[t++] = '0' + u % 10; u /= 10; }
    while (t) buf[i++] = tmp[--t];
    buf[i] = 0; write(1, buf, i);
}
int main(int argc, char **argv)
{
    (void)argc; (void)argv;
    for (int i = 1; i <= 100; i++)
    {
        if (i % 15 == 0) write(1, "fizzbuzz", 8);
        else if (i % 3 == 0) write(1, "fizz", 4);
        else if (i % 5 == 0) write(1, "buzz", 4);
        else pnum(i);
        write(1, "\n", 1);
    }
    return 0;
}
