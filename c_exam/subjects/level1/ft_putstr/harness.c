/* Harness: ft_putstr (Level 1, Funktion)
 * Tests: normaler Text, leer, Sonderzeichen, langer Text – stdout-Abfangen. */
#include "testlib.h"

void ft_putstr(char *str);

static char g_arg[500000];

static void cap_hello(void *p)   { (void)p; (void)ft_putstr; ft_putstr((char *)"hello"); }
static void cap_empty(void *p)   { (void)p; ft_putstr((char *)""); }
static void cap_special(void *p) { (void)p; ft_putstr((char *)"a b c\tü ä ö\n!"); }
static void cap_long(void *p)    { (void)p; ft_putstr(g_arg); }

int main(void)
{
    for (int i = 0; i < 499999; i++)
        g_arg[i] = 'a' + (i % 26);
    g_arg[499999] = '\0';

    char *out;
    out = tl_capture(cap_hello);
    tl_check_str("ft_putstr(\"hello\")", out, "hello");
    free(out);

    out = tl_capture(cap_empty);
    tl_check_str("ft_putstr(\"\")", out, "");
    free(out);

    out = tl_capture(cap_special);
    tl_check_str("ft_putstr(Sonderzeichen)", out, "a b c\tü ä ö\n!");
    free(out);

    out = tl_capture(cap_long);
    tl_check_int("ft_putstr(500000 Zeichen): Länge",
                 (out != NULL) ? (long long)strlen(out) : -1, 499999);
    free(out);

    return tl_summary();
}