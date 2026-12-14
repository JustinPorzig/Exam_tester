/* Harness: wdmatch (Level 2, Programm)
 * Ist s1 als Subsequenz von s2 schreibbar? -> s1+\n oder nur \n. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"faya";
    av[2] = (char *)"fgvvfdxcacpolhyghbreda"; av[3] = NULL;
    tl_run_prog("wdmatch: faya/…a", prog, av, "faya\n");

    av[1] = (char *)"faya"; av[2] = (char *)"fgvvfdxcacpolhyghbred";
    tl_run_prog("wdmatch: faya/…d (kein a)", prog, av, "\n");

    av[1] = (char *)"quarante deux";
    av[2] = (char *)"qfqfsudf arzgsayns tsregfdgs sjytdekuoixq ";
    tl_run_prog("wdmatch: quarante deux", prog, av, "quarante deux\n");

    av[1] = (char *)"error"; av[2] = (char *)"rrerrrfiiljdfxjyuifrrvcoojh";
    tl_run_prog("wdmatch: error/…", prog, av, "\n");

    av[1] = NULL;
    tl_run_prog("wdmatch: kein Argument", prog, av, "\n");

    av[1] = (char *)""; av[2] = (char *)"abc";
    tl_run_prog("wdmatch: s1 leer", prog, av, "\n");

    av[1] = (char *)"abc"; av[2] = (char *)"abc";
    tl_run_prog("wdmatch: identisch", prog, av, "abc\n");

    av[1] = (char *)"abc"; av[2] = (char *)"aabbcc";
    tl_run_prog("wdmatch: abc in aabbcc", prog, av, "abc\n");

    return tl_summary();
}