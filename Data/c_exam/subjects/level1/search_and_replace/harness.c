/* Harness: search_and_replace (Level 1, Programm)
 * Tests: Beispiele der Aufgabe (alle Vorkommen ersetzt), falsche Arganzahl. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"Papache est un sabre";
    av[2] = (char *)"a"; av[3] = (char *)"o"; av[4] = NULL;
    tl_run_prog("search_and_replace: Papache a->o", prog, av, "Popoche est un sobre\n");

    av[1] = (char *)"zaz"; av[2] = (char *)"art"; av[3] = (char *)"zul";
    tl_run_prog("search_and_replace: 2-Char-Argument", prog, av, "\n");

    av[1] = (char *)"zaz"; av[2] = (char *)"r"; av[3] = (char *)"u";
    tl_run_prog("search_and_replace: Buchstabe nicht enthalten", prog, av, "zaz\n");

    av[1] = (char *)"jacob"; av[2] = (char *)"a"; av[3] = (char *)"b"; av[4] = (char *)"c"; av[5] = (char *)"e"; av[6] = NULL;
    tl_run_prog("search_and_replace: 5 Argumente", prog, av, "\n");

    av[1] = (char *)"ZoZ eT Dovid oiME le METol."; av[2] = (char *)"o"; av[3] = (char *)"a"; av[4] = NULL;
    tl_run_prog("search_and_replace: Gemischt", prog, av, "ZaZ eT David aiME le METal.\n");

    av[1] = (char *)"wNcOre Un ExEmPle Pas Facilw a Ecrirw "; av[2] = (char *)"w"; av[3] = (char *)"e"; av[4] = NULL;
    tl_run_prog("search_and_replace: trailing space", prog, av, "eNcOre Un ExEmPle Pas Facile a Ecrire \n");

    av[1] = NULL;
    tl_run_prog("search_and_replace: kein Argument", prog, av, "\n");

    return tl_summary();
}