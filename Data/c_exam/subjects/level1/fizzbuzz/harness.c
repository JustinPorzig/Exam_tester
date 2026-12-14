/* Harness: fizzbuzz (Level 1, Programm)
 * Test: Vollständige Ausgabe 1..100 – wird im Harnessgeneriert. */
#include "testlib.h"
#include <stdio.h>

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[2];
    av[0] = (char *)prog; av[1] = NULL;

    /* Erwartete Ausgabe erzeugen */
    static char expected[4096];
    size_t off = 0;
    for (int i = 1; i <= 100; i++)
    {
        const char *word;
        char numbuf[16];
        if (i % 15 == 0)
            word = "fizzbuzz";
        else if (i % 3 == 0)
            word = "fizz";
        else if (i % 5 == 0)
            word = "buzz";
        else
        {
            snprintf(numbuf, sizeof(numbuf), "%d", i);
            word = numbuf;
        }
        off += (size_t)sprintf(expected + off, "%s\n", word);
    }
    expected[off] = '\0';

    tl_run_prog("fizzbuzz: 1..100 vollständig", prog, av, expected);
    return tl_summary();
}