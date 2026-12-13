/* Harness: last_word (Level 2, Programm)
 * Wie first_word, aber letztes Wort. Beispiele + Randfälle. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"FOR PONY"; av[2] = NULL;
    tl_run_prog("last_word: \"FOR PONY\"", prog, av, "PONY\n");

    av[1] = (char *)"this        ...       is sparta, then again, maybe    not";
    tl_run_prog("last_word: Beispielsatz", prog, av, "not\n");

    av[1] = (char *)"   ";
    tl_run_prog("last_word: nur Leerzeichen", prog, av, "\n");

    av[1] = (char *)"a"; av[2] = (char *)"b"; av[3] = NULL;
    tl_run_prog("last_word: zwei Argumente", prog, av, "\n");

    av[1] = (char *)"  lorem,ipsum  "; av[2] = NULL;
    tl_run_prog("last_word: Leer drumherum", prog, av, "lorem,ipsum\n");

    av[1] = (char *)"";
    tl_run_prog("last_word: leer", prog, av, "\n");

    av[1] = NULL;
    tl_run_prog("last_word: kein Argument", prog, av, "\n");

    av[1] = (char *)"ein\tWort\tmit\tTabs"; av[2] = NULL;
    tl_run_prog("last_word: Tabs", prog, av, "Tabs\n");

    return tl_summary();
}