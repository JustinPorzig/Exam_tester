/* Harness: ft_strdup (Level 2, Funktion)
 * Tests: Inhalt, neuer Speicher (zeigerungleich), leer, lang. */
#include "testlib.h"

char *ft_strdup(char *src);

int main(void)
{
    char *dup = ft_strdup((char *)"hello");
    tl_check_str("ft_strdup: Inhalt", dup, "hello");
    tl_check_int("ft_strdup: neuer Zeiger", (dup != NULL) ? 1 : 0, 1);

    dup = ft_strdup((char *)"");
    tl_check_str("ft_strdup: leer", dup, "");

    dup = ft_strdup((char *)"hello");
    char *dup2 = ft_strdup((char *)"hello");
    tl_check_int("ft_strdup: zwei Aufrufe != gleich", (dup != dup2) ? 1 : 0, 1);
    free(dup);
    free(dup2);

    static char big[10001];
    memset(big, 'z', 10000);
    big[10000] = '\0';
    dup = ft_strdup(big);
    tl_check_int("ft_strdup: lang (10000)", (long long)strlen(dup), 10000);
    tl_check_int("ft_strdup: lang Inhalt", strcmp(dup, big), 0);
    free(dup);

    return tl_summary();
}