/* Harness: alpha_mirror (Level 2, Programm)
 * a<->z, Z<->A spiegel; Case bleibt. Beispiele + Randfälle. */
#include "testlib.h"
#include <ctype.h>

static void mirror(const char *in, char *out, size_t outsize)
{
    size_t o = 0;
    for (const char *p = in; *p && o + 1 < outsize; p++)
    {
        unsigned char c = (unsigned char)*p;
        if (isalpha(c))
        {
            char base = isupper(c) ? 'A' : 'a';
            char top = isupper(c) ? 'Z' : 'z';
            out[o++] = (char)(base + (top - c));
        }
        else
            out[o++] = (char)c;
    }
    out[o] = '\0';
    if (o + 1 < outsize)
    {
        out[o++] = '\n';
        out[o] = '\0';
    }
}

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];
    static char in[512], exp[2048];

    snprintf(in, sizeof(in), "abc");
    mirror(in, exp, sizeof(exp));
    av[0] = (char *)prog; av[1] = in; av[2] = NULL;
    tl_run_prog("alpha_mirror: \"abc\"", prog, av, exp);

    snprintf(in, sizeof(in), "My horse is Amazing.");
    mirror(in, exp, sizeof(exp));
    av[1] = in;
    tl_run_prog("alpha_mirror: Beispielsatz", prog, av, exp);

    av[1] = NULL;
    tl_run_prog("alpha_mirror: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("alpha_mirror: \"\"", prog, av, "\n");

    snprintf(in, sizeof(in), "zZ 123");
    mirror(in, exp, sizeof(exp));
    av[1] = in;
    tl_run_prog("alpha_mirror: zZ 123", prog, av, exp);

    return tl_summary();
}