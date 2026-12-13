/* Harness: ft_rrange (Level 3, Funktion)
 * int *ft_rrange(int start, int end); absteigend, inklusive start/end.
 * Enthalten: INT_MIN/INT_MAX-Fenster (analog ft_range, begrenzt). */
#include "testlib.h"
#include <limits.h>

int *ft_rrange(int start, int end);

static void check_rrange(const char *name, int start, int end, long long expected)
{
    int *r = ft_rrange(start, end);
    if (r == NULL)
    {
        tl_fail(name, "Rückgabe NULL");
        return;
    }
    long long s = (long long)start, e = (long long)end;
    /*-ft_rrange: Array beginnt bei end und endet bei start (inkel. start/end) */
    tl_check_int(name, (long long)r[0], e);
    tl_check_int(name, (long long)r[expected - 1], s);
    tl_check_int(name, (long long)r[expected / 2],
                 e + ((s <= e) ? -(expected / 2) : (expected / 2)));
    if (expected <= 1000000)
    {
        int ok = 1;
        for (long long i = 0; i < expected; i++)
        {
            long long want = e + ((s <= e) ? -i : i);
            if ((long long)r[i] != want)
            {
                ok = 0;
                break;
            }
        }
        tl_check_int(name, ok, 1);
    }
}

int main(void)
{
    check_rrange("ft_rrange(3,1)", 3, 1, 3);
    check_rrange("ft_rrange(0,0)", 0, 0, 1);
    check_rrange("ft_rrange(-1,-3)", -1, -3, 3);
    check_rrange("ft_rrange(3,-3)", 3, -3, 7);
    check_rrange("ft_rrange(0,3)", 0, 3, 4);
    check_rrange("ft_rrange(-3,0)", -3, 0, 4);
    check_rrange("ft_rrange(5,5)", 5, 5, 1);
    check_rrange("ft_rrange(INT_MIN+3, INT_MIN)", INT_MIN + 3, INT_MIN, 4);
    check_rrange("ft_rrange(INT_MIN, INT_MIN)", INT_MIN, INT_MIN, 1);
    check_rrange("ft_rrange(INT_MAX, INT_MAX-3)", INT_MAX, INT_MAX - 3, 4);
    check_rrange("ft_rrange(INT_MAX, INT_MAX)", INT_MAX, INT_MAX, 1);
    check_rrange("ft_rrange(100000, -100000)", 100000, -100000, 200001);
    check_rrange("ft_rrange(1000000, -1000000)", 1000000, -1000000, 2000001);
    check_rrange("ft_rrange(INT_MIN+2000, INT_MIN+1000)",
                INT_MIN + 2000, INT_MIN + 1000, 1001);
    check_rrange("ft_rrange(INT_MAX-1000, INT_MAX-2000)",
                INT_MAX - 1000, INT_MAX - 2000, 1001);
    return tl_summary();
}