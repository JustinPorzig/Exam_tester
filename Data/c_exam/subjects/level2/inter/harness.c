/* Harness: inter (Level 2, Programm)
 * Gemeinsame Zeichen ohne Duplikate, in Reihenfolge des ersten Strings. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"padinton";
    av[2] = (char *)"paqefwtdjetyiytjneytjoeyjnejeyj"; av[3] = NULL;
    tl_run_prog("inter: padinton/…", prog, av, "padinto\n");

    av[1] = (char *)"ddf6vewg64f"; av[2] = (char *)"gtwthgdwthdwgefewehgwrekhwjwi";
    tl_run_prog("inter: ddf6vewg64f/…", prog, av, "dfewg\n");

    av[1] = (char *)"rien"; av[2] = (char *)"cettephrasenecomparerien";
    tl_run_prog("inter: rien/…", prog, av, "rien\n");

    av[1] = NULL;
    tl_run_prog("inter: kein Argument", prog, av, "\n");

    av[1] = (char *)"rien"; av[2] = NULL;
    tl_run_prog("inter: ein Argument", prog, av, "\n");

    av[1] = (char *)""; av[2] = (char *)"abc";
    tl_run_prog("inter: erster leer", prog, av, "\n");

    av[1] = (char *)"abc"; av[2] = (char *)"abc";
    tl_run_prog("inter: identisch", prog, av, "abc\n");

    return tl_summary();
}