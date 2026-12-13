/* Harness: ft_strcpy (Level 1, Funktion)
 * Tests: Inhalt, Rückgabewert==s1, leerer Source, langer Source, Canary
 * (keine Writes hinter dem NUL). */
#include "testlib.h"

char *ft_strcpy(char *s1, char *s2);

int main(void)
{
    char dest[64];
    char *src1 = (char *)"hello";

    memset(dest, 'X', sizeof(dest));
    char *ret = ft_strcpy(dest, src1);
    tl_check_str("ft_strcpy: Inhalt", dest, "hello");
    tl_check_int("ft_strcpy: Rückgabe == s1", (long long)(ret == dest), 1);

    /* Canary: darf hinter dem kopierten String nicht schreiben */
    char big[128];
    memset(big, 'X', sizeof(big));
    char *d2 = big + 16;
    ft_strcpy(d2, (char *)"abc");
    tl_check_str("ft_strcpy: Canary-Inhalt", d2, "abc");
    tl_check_int("ft_strcpy: Canary intakt (byte 4)",
                 (big[16 + 4] == 'X') ? 1 : 0, 1);

    /* Leerer Source */
    memset(dest, 'X', sizeof(dest));
    ft_strcpy(dest, (char *)"");
    tl_check_int("ft_strcpy: leerer Source -> dest[0]==0", dest[0] == '\0', 1);
    tl_check_int("ft_strcpy: leerer Source -> Canary intakt", dest[1] == 'X', 1);

    /* Langer Source (60 Zeichen + NUL passt in dest[64]) */
    char longsrc[61];
    for (int i = 0; i < 60; i++)
        longsrc[i] = 'a' + (i % 26);
    longsrc[60] = '\0';
    memset(dest, 'X', sizeof(dest));
    ft_strcpy(dest, longsrc);
    tl_check_int("ft_strcpy: langer Source: strlen", (long long)strlen(dest), 60);
    tl_check_int("ft_strcpy: langer Source: Inhalt", strcmp(dest, longsrc), 0);

    return tl_summary();
}