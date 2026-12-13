/* Harness: first_word (Level 1, Programm)
 * Tests: Aufgaben-Beispiele + Randfälle (keine/mehrere Argumente, leer, Tabs) */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"FOR PONY"; av[2] = NULL;
    tl_run_prog("first_word: \"FOR PONY\"", prog, av, "FOR\n");

    av[1] = (char *)"this        ...    is sparta, then again, maybe    not"; av[2] = NULL;
    tl_run_prog("first_word: Beispielsatz", prog, av, "this\n");

    av[1] = (char *)"   "; av[2] = NULL;
    tl_run_prog("first_word: nur Leerzeichen", prog, av, "\n");

    av[1] = (char *)"a"; av[2] = (char *)"b"; av[3] = NULL;
    tl_run_prog("first_word: zwei Argumente", prog, av, "\n");

    av[1] = (char *)"  lorem,ipsum  "; av[2] = NULL;
    tl_run_prog("first_word: Leer drumherum", prog, av, "lorem,ipsum\n");

    av[1] = (char *)""; av[2] = NULL;
    tl_run_prog("first_word: leerer String", prog, av, "\n");

    av[1] = (char *)"erstes\tzweites"; av[2] = NULL;
    tl_run_prog("first_word: Tab-Trennung", prog, av, "erstes\n");

    av[1] = NULL;
    tl_run_prog("first_word: kein Argument", prog, av, "\n");

    return tl_summary();
}