/* Harness: ft_strrev (Level 2, Funktion)
 * In-Place-Udrehung; muss den übergebenen Zeiger zurückgeben. */
#include "testlib.h"

char *ft_strrev(char *str);

int main(void)
{
    char buf[64];

    strcpy(buf, "hello");
    char *ret = ft_strrev(buf);
    tl_check_str("ft_strrev: \"hello\"", buf, "olleh");
    tl_check_int("ft_strrev: Rückgabe == Zeiger", (ret == buf) ? 1 : 0, 1);

    strcpy(buf, "");
    ft_strrev(buf);
    tl_check_int("ft_strrev: leer", buf[0] == '\0', 1);

    strcpy(buf, "a");
    ft_strrev(buf);
    tl_check_str("ft_strrev: ein Zeichen", buf, "a");

    strcpy(buf, "abcba");
    ft_strrev(buf);
    tl_check_str("ft_strrev: Palindrom", buf, "abcba");

    strcpy(buf, "12345");
    ft_strrev(buf);
    tl_check_str("ft_strrev: Ziffern", buf, "54321");

    char longbuf[1001];
    for (int i = 0; i < 1000; i++)
        longbuf[i] = 'a' + (i % 26);
    longbuf[1000] = '\0';
    ft_strrev(longbuf);
    tl_check_int("ft_strrev: lang: erste", longbuf[0], 'a' + 999 % 26);
    tl_check_int("ft_strrev: lang: letzte", longbuf[999], 'a');
    tl_check_int("ft_strrev: lang: Länge", (long long)strlen(longbuf), 1000);

    return tl_summary();
}