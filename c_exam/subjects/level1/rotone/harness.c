/* Harness: rotone (Level 1, Programm)
 * Jeder Buchstabe -> nächster; z->a, Z->A. Beispiele + Randfälle. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"abc"; av[2] = NULL;
    tl_run_prog("rotone: \"abc\"", prog, av, "bcd\n");

    av[1] = (char *)"Les stagiaires du staff ne sentent pas toujours tres bon.";
    tl_run_prog("rotone: Beispielsatz", prog, av,
                "Mft tubhjbjsft ev tubgg of tfoufou qbt upvkpvst usft cpo.\n");

    av[1] = (char *)"AkjhZ zLKIJz , 23y ";
    tl_run_prog("rotone: mit trailing space", prog, av, "BlkiA aMLJKa , 23z \n");

    av[1] = NULL;
    tl_run_prog("rotone: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("rotone: \"\"", prog, av, "\n");

    av[1] = (char *)"zZ";
    tl_run_prog("rotone: zZ -> aA", prog, av, "aA\n");

    av[1] = (char *)"xyz XYZ";
    tl_run_prog("rotone: xyz XYZ", prog, av, "yza YZA\n");

    return tl_summary();
}