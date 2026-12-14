/* Harness: repeat_alpha (Level 1, Programm)
 * Erwartete Ausgaben werden im Harness generiert (Buchstabe n-mal,
 * Index im Alphabet; Case bleibt erhalten). */
#include "testlib.h"
#include <ctype.h>

/* Erzeugt Erwartung für repeat_alpha */
static void expected_repeat(const char *in, char *out, size_t outsize)
{
    size_t o = 0;
    for (const char *p = in; *p && o + 2 < outsize; p++)
    {
        if (isalpha((unsigned char)*p))
        {
            int n = 1 + tolower((unsigned char)*p) - 'a';
            char c = *p;
            for (int i = 0; i < n && o + 1 < outsize; i++)
                out[o++] = c;
        }
        else
            out[o++] = *p;
    }
    out[o] = '\0';
    /* Newline anhängen, falls Platz */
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

    /* Test 1: "abc" -> abbccc */
    snprintf(in, sizeof(in), "abc");
    expected_repeat(in, exp, sizeof(exp));
    av[0] = (char *)prog; av[1] = in; av[2] = NULL;
    tl_run_prog("repeat_alpha: \"abc\"", prog, av, exp);

    /* Test 2: "Alex." -> A + 12x l + 5x e + 24x x + "." */
    snprintf(in, sizeof(in), "Alex.");
    expected_repeat(in, exp, sizeof(exp));
    av[1] = in;
    tl_run_prog("repeat_alpha: \"Alex.\"", prog, av, exp);

    /* Test 3: "abacadaba 42!" */
    snprintf(in, sizeof(in), "abacadaba 42!");
    expected_repeat(in, exp, sizeof(exp));
    av[1] = in;
    tl_run_prog("repeat_alpha: \"abacadaba 42!\"", prog, av, exp);

    /* Test 4: kein Argument -> "\n" */
    av[1] = NULL;
    tl_run_prog("repeat_alpha: kein Argument", prog, av, "\n");

    /* Test 5: leerer String -> "\n" */
    av[1] = (char *)"";
    tl_run_prog("repeat_alpha: \"\"", prog, av, "\n");

    /* Test 6: nur Nicht-Buchstaben */
    av[1] = (char *)"123!";
    tl_run_prog("repeat_alpha: \"123!\"", prog, av, "123!\n");

    return tl_summary();
}