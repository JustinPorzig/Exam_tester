/* Harness: ft_swap (Level 1, Funktion)
 * Tests: positive/wertungen, negative, INT_MIN/INT_MAX, same pointer. */
#include "testlib.h"
#include <limits.h>

void ft_swap(int *a, int *b);

int main(void)
{
    int a = 1, b = 2;
    ft_swap(&a, &b);
    tl_check_int("ft_swap: 1,2 -> 2,1 (a)", a, 2);
    tl_check_int("ft_swap: 1,2 -> 2,1 (b)", b, 1);

    int c = -5, d = 7;
    ft_swap(&c, &d);
    tl_check_int("ft_swap: negativ (c)", c, 7);
    tl_check_int("ft_swap: negativ (d)", d, -5);

    int e = INT_MIN, f = INT_MAX;
    ft_swap(&e, &f);
    tl_check_int("ft_swap: INT_MIN/INT_MAX (e)", (long long)e, (long long)INT_MAX);
    tl_check_int("ft_swap: INT_MIN/INT_MAX (f)", (long long)f, (long long)INT_MIN);

    /* gleicher Zeiger: Wert darf nicht verloren gehen */
    int x = 42;
    ft_swap(&x, &x);
    tl_check_int("ft_swap: &x,&x -> x bleibt 42", x, 42);

    int g = 0, h = 0;
    ft_swap(&g, &h);
    tl_check_int("ft_swap: 0,0 (g)", g, 0);
    tl_check_int("ft_swap: 0,0 (h)", h, 0);

    return tl_summary();
}