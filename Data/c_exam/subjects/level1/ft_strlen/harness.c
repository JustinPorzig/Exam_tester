/* Harness: ft_strlen (Level 1, Funktion)
 * Tests: leer, einfach, lang, Inhalt mit Sonderzeichen. */
#include "testlib.h"

int ft_strlen(char *str);

int main(void)
{
    tl_check_int("ft_strlen(\"\")", ft_strlen((char *)""), 0);
    tl_check_int("ft_strlen(\"a\")", ft_strlen((char *)"a"), 1);
    tl_check_int("ft_strlen(\"hello\")", ft_strlen((char *)"hello"), 5);
    tl_check_int("ft_strlen(\"hello world\")", ft_strlen((char *)"hello world"), 11);

    static char big[10001];
    memset(big, 'x', 10000);
    big[10000] = '\0';
    tl_check_int("ft_strlen(10000)", ft_strlen(big), 10000);

    tl_check_int("ft_strlen(Umlaute)", ft_strlen((char *)"füüm"), 6);
    return tl_summary();
}