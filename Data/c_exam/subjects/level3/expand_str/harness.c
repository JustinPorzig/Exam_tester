/* Harness: expand_str (Level 3, Programm)
 * Genau drei Spaces zwischen Wörtern. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"See? It's easy to print the same thing"; av[2] = NULL;
    tl_run_prog("expand_str: normal", prog, av, "See?   It's   easy   to   print   the   same   thing\n");

    av[1] = (char *)" this        time it      will     be    more complex  ";
    tl_run_prog("expand_str: mehrere Spaces", prog, av, "this   time   it   will   be   more   complex\n");

    av[1] = (char *)"No S*** Sherlock..."; av[2] = (char *)"nAw S*** ShErLaWQ..."; av[3] = NULL;
    tl_run_prog("expand_str: zwei Argumente", prog, av, "\n");

    av[1] = (char *)""; av[2] = NULL;
    tl_run_prog("expand_str: leer", prog, av, "\n");

    av[1] = NULL;
    tl_run_prog("expand_str: kein Argument", prog, av, "\n");

    av[1] = (char *)"   "; av[2] = NULL;
    tl_run_prog("expand_str: nur Spaces", prog, av, "\n");

    av[1] = (char *)"a\tb\tc"; av[2] = NULL;
    tl_run_prog("expand_str: Tabs", prog, av, "a   b   c\n");

    return tl_summary();
}