/* Harness: snake_to_camel (Level 2, Programm)
 * snake_case -> lowerCamelCase. Beispiele + Randfälle. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog; av[1] = (char *)"here_is_a_snake_case_word"; av[2] = NULL;
    tl_run_prog("snake_to_camel: Beispielsatz", prog, av, "hereIsASnakeCaseWord\n");

    av[1] = (char *)"hello_world";
    tl_run_prog("snake_to_camel: \"hello_world\"", prog, av, "helloWorld\n");

    av[1] = NULL;
    tl_run_prog("snake_to_camel: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("snake_to_camel: \"\"", prog, av, "\n");

    av[1] = (char *)"lowercase";
    tl_run_prog("snake_to_camel: kein underscore", prog, av, "lowercase\n");

    av[1] = (char *)"a_b";
    tl_run_prog("snake_to_camel: \"a_b\"", prog, av, "aB\n");

    av[1] = (char *)"_";
    tl_run_prog("snake_to_camel: nur underscore", prog, av, "\n");

    return tl_summary();
}