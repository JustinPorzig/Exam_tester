/* Harness: rot_13 (Level 1, Programm)
 * Caesar um 13; Beispiele der Aufgabe + Randfälle. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"abc"; av[2] = NULL;
    tl_run_prog("rot_13: \"abc\"", prog, av, "nop\n");

    av[1] = (char *)"My horse is Amazing.";
    tl_run_prog("rot_13: Beispielsatz", prog, av, "Zl ubefr vf Nznmvat.\n");

    av[1] = (char *)"AkjhZ zLKIJz , 23y ";
    tl_run_prog("rot_13: mit trailing space", prog, av, "NxwuM mYXVWm , 23l \n");

    av[1] = NULL;
    tl_run_prog("rot_13: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("rot_13: \"\"", prog, av, "\n");

    av[1] = (char *)"zZ";
    tl_run_prog("rot_13: zZ -> mM", prog, av, "mM\n");

    av[1] = (char *)"abc 123 !@";
    tl_run_prog("rot_13: Ziffern/Symbole unverändert", prog, av, "nop 123 !@\n");

    return tl_summary();
}