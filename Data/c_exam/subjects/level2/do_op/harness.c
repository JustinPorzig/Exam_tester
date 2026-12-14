/* Harness: do_op (Level 2, Programm)
 * argv[1] op argv[3]; op aus + - * / %. Beispiele + Negativzahlen. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"123"; av[2] = (char *)"*"; av[3] = (char *)"456"; av[4] = NULL;
    tl_run_prog("do_op: 123*456", prog, av, "56088\n");

    av[1] = (char *)"9828"; av[2] = (char *)"/"; av[3] = (char *)"234";
    tl_run_prog("do_op: 9828/234", prog, av, "42\n");

    av[1] = (char *)"1"; av[2] = (char *)"+"; av[3] = (char *)"-43";
    tl_run_prog("do_op: 1+(-43)", prog, av, "-42\n");

    av[1] = (char *)"-12"; av[2] = (char *)"*"; av[3] = (char *)"-12";
    tl_run_prog("do_op: (-12)*(-12)", prog, av, "144\n");

    av[1] = (char *)"10"; av[2] = (char *)"%"; av[3] = (char *)"3";
    tl_run_prog("do_op: 10%3", prog, av, "1\n");

    av[1] = (char *)"-7"; av[2] = (char *)"/"; av[3] = (char *)"2";
    tl_run_prog("do_op: (-7)/2 (C-Truncation)", prog, av, "-3\n");

    av[1] = NULL;
    tl_run_prog("do_op: kein Argument", prog, av, "\n");

    av[1] = (char *)"1"; av[2] = (char *)"+"; av[3] = NULL;
    tl_run_prog("do_op: nur 2 Argumente", prog, av, "\n");

    return tl_summary();
}