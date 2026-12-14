/* Harness: camel_to_snake (Level 2, Programm)
 * lowerCamelCase -> snake_case. Beispiele + Randfälle. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"hereIsACamelCaseWord"; av[2] = NULL;
    tl_run_prog("camel_to_snake: Beispielsatz", prog, av, "here_is_a_camel_case_word\n");

    av[1] = (char *)"helloWorld";
    tl_run_prog("camel_to_snake: \"helloWorld\"", prog, av, "hello_world\n");

    av[1] = NULL;
    tl_run_prog("camel_to_snake: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("camel_to_snake: \"\"", prog, av, "\n");

    av[1] = (char *)"lowercase";
    tl_run_prog("camel_to_snake: nur klein", prog, av, "lowercase\n");

    av[1] = (char *)"aB";
    tl_run_prog("camel_to_snake: \"aB\"", prog, av, "a_b\n");

    av[1] = (char *)"A";
    tl_run_prog("camel_to_snake: \"A\"", prog, av, "a\n");

    return tl_summary();
}