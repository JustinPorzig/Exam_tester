/* Harness: ft_itoa (Level 4, Funktion)
 * char *ft_itoa(int nbr); mallocter String. */
#include "testlib.h"
#include <limits.h>

char *ft_itoa(int nbr);

static void check_itoa(int nbr)
{
    char *s = ft_itoa(nbr);
    char expected[16];
    snprintf(expected, sizeof(expected), "%d", nbr);
    tl_check_str("ft_itoa", s, expected);
    free(s);
}

int main(void)
{
    check_itoa(0);
    check_itoa(1);
    check_itoa(-1);
    check_itoa(42);
    check_itoa(-42);
    check_itoa(2147483647);
    check_itoa(-2147483647 - 1);
    check_itoa(1000);
    check_itoa(-1000);
    return tl_summary();
}