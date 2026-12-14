/* Harness: ft_strcmp (Level 2, Funktion)
 * Verhalten wie strcmp (Vorzeichen). Test inkl. High-Byte (unsigned char). */
#include "testlib.h"

int ft_strcmp(char *s1, char *s2);

static void sign_case(const char *name, char *a, char *b)
{
    int mine = ft_strcmp(a, b);
    int ref = strcmp(a, b);
    tl_check_int(name, (mine < 0 ? -1 : (mine > 0 ? 1 : 0)),
                 (ref < 0 ? -1 : (ref > 0 ? 1 : 0)));
}

int main(void)
{
    sign_case("ft_strcmp: gleich", (char *)"hello", (char *)"hello");
    sign_case("ft_strcmp: lauter", (char *)"hello", (char *)"abd");
    sign_case("ft_strcmp: kleiner", (char *)"abd", (char *)"hello");
    sign_case("ft_strcmp: Präfix", (char *)"hell", (char *)"hello");
    sign_case("ft_strcmp: leer", (char *)"", (char *) "");
    sign_case("ft_strcmp: leer vs. Text", (char *)"", (char *)"a");
    sign_case("ft_strcmp: \\xff vs. \"\" (unsigned char!)",
              (char *)"\xff", (char *)"");
    sign_case("ft_strcmp: \\xff vs. \\x01", (char *)"\xff", (char *)"\x01");
    sign_case("ft_strcmp: Grossbuchstabe", (char *)"ABC", (char *)"abc");
    return tl_summary();
}