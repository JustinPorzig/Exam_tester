/* Harness: rstr_capitalizer (Level 3, Programm)
 * Letztes Buchstaben-Zeichen jedes Wortes GROSS, Rest klein (s. Assignment). */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog;
    av[1] = (char *)"PuT tHiNGs iN OrDeR oF tHeIr ApPeArAnCe"; av[2] = NULL;
    tl_run_prog("rstr_capitalizer: normal", prog, av,
                "puT thingS iN ordeR oF theiR appearancE\n");

    av[1] = (char *)"thAT lAst teSt caSE  hAs a 3:2 diFferent output...  ";
    tl_run_prog("rstr_capitalizer: gemischt + trailing spaces", prog, av,
                "thaT lasT tesT casE  haS A 3:2 differe" "nT outpuT...  \n");

    av[1] = NULL;
    tl_run_prog("rstr_capitalizer: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("rstr_capitalizer: leer", prog, av, "\n");

    av[1] = (char *)"123 abc";
    tl_run_prog("rstr_capitalizer: Ziffern", prog, av, "123 abC\n");

    av[1] = (char *)"a b";
    tl_run_prog("rstr_capitalizer: Einzelbuchstaben", prog, av, "A B\n");

    return tl_summary();
}