/* Harness: str_capitalizer (Level 3, Programm)
 * Wie rstr_capitalizer (nur Buchstaben nach Space/Start gross). */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog;
    av[1] = (char *)"PuT tHiNGs iN OrDeR oF tHeIr ApPeArAnCe"; av[2] = NULL;
    tl_run_prog("str_capitalizer: normal", prog, av,
                "Put Things In Order Of Their Appearance\n");

    av[1] = (char *)"thAT lAst teSt caSE  hAs a 3:2 diFferent output...  ";
    tl_run_prog("str_capitalizer: gemischt + trailing spaces", prog, av,
                "That Last Test Case  Has A 3:2 Different Output...  \n");

    av[1] = NULL;
    tl_run_prog("str_capitalizer: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("str_capitalizer: leer", prog, av, "\n");

    av[1] = (char *)"123 abc";
    tl_run_prog("str_capitalizer: Ziffern", prog, av, "123 Abc\n");

    av[1] = (char *)"a b";
    tl_run_prog("str_capitalizer: Einzelbuchstaben", prog, av, "A B\n");

    return tl_summary();
}