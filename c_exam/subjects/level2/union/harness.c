/* Harness: union (Level 2, Programm)
 * Zeichen aus beiden Strings, ohne Duplikate, in Reihenfolge des
 * Command-Arrays (erster String zuerst, dann neue aus zweitem). */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"zpadinton";
    av[2] = (char *)"paqefwtdjetyiytjneytjoeyjnejeyj"; av[3] = NULL;
    tl_run_prog("union: zpadinton/…", prog, av, "zpadintoqefwjy\n");

    av[1] = (char *)"ddf6vewg64f"; av[2] = (char *)"gtwthgdwthdwfteewhrtag6h4ffdhsd";
    tl_run_prog("union: ddf6vewg64f/…", prog, av, "df6vewg4thras\n");

    av[1] = (char *)"rien"; av[2] = (char *)"cette phrase ne cache rien";
    tl_run_prog("union: rien/…", prog, av, "rienct phas\n");

    av[1] = NULL;
    tl_run_prog("union: kein Argument", prog, av, "\n");

    av[1] = (char *)"rien"; av[2] = NULL;
    tl_run_prog("union: ein Argument", prog, av, "\n");

    av[1] = (char *)""; av[2] = (char *)"";
    tl_run_prog("union: beide leer", prog, av, "\n");

    return tl_summary();
}