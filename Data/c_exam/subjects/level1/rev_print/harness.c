/* Harness: rev_print (Level 1, Programm)
 * Tests: Beispiele der Aufgabe + Randfälle. */
#include "testlib.h"
#include <string.h>

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"zaz"; av[2] = NULL;
    tl_run_prog("rev_print: \"zaz\"", prog, av, "zaz\n");

    av[1] = (char *)"dub0 a POIL";
    tl_run_prog("rev_print: \"dub0 a POIL\"", prog, av, "LIOP a 0bud\n");

    av[1] = NULL;
    tl_run_prog("rev_print: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("rev_print: \"\"", prog, av, "\n");

    av[1] = (char *)"a";
    tl_run_prog("rev_print: ein Zeichen", prog, av, "a\n");

    av[1] = (char *)"12345";
    tl_run_prog("rev_print: Ziffern", prog, av, "54321\n");

    av[1] = (char *)"Umlaute äüö";
    {
        char in[64];
        snprintf(in, sizeof(in), "%s", "Umlaute äüö");
        /* erwartet: rückwärts, byte-weise (UTF-8 kann rotiert werden) */
        char exp[64];
        size_t n = strlen(in);
        for (size_t i = 0; i < n; i++)
            exp[i] = in[n - 1 - i];
        exp[n] = '\0';
        strncat(exp, "\n", sizeof(exp) - strlen(exp) - 1);
        av[1] = in;
        tl_run_prog("rev_print: Umlaute", prog, av, exp);
    }

    return tl_summary();
}