/* Harness: ft_atoi (Level 2, Funktion)
 * Tests: normal, negativ, Whitespace, leer, Text, INT_MAX/INT_MIN, '+' */
#include "testlib.h"
#include <limits.h>

int ft_atoi(const char *str);

int main(void)
{
    tl_check_int("ft_atoi(\"123\")", ft_atoi("123"), 123);
    tl_check_int("ft_atoi(\"-123\")", ft_atoi("-123"), -123);
    tl_check_int("ft_atoi(\"0\")", ft_atoi("0"), 0);
    tl_check_int("ft_atoi(\"\")", ft_atoi(""), 0);
    tl_check_int("ft_atoi(\"abc\")", ft_atoi("abc"), 0);
    tl_check_int("ft_atoi(\"  42\")", ft_atoi("  42"), 42);
    tl_check_int("ft_atoi(\"+42\")", ft_atoi("+42"), 42);
    tl_check_int("ft_atoi(\"42abc\")", ft_atoi("42abc"), 42);
    tl_check_int("ft_atoi(\"-45abc\")", ft_atoi("-45abc"), -45);
    tl_check_int("ft_atoi(INT_MAX)", ft_atoi("2147483647"), (long long)INT_MAX);
    tl_check_int("ft_atoi(INT_MIN)", ft_atoi("-2147483648"), (long long)INT_MIN);
    tl_check_int("ft_atoi(\"\\t\\n 9\")", ft_atoi("\t\n 9"), 9);
    return tl_summary();
}