/* Harness: ft_range (Level 3, Funktion)
 * int *ft_range(int start, int end); inklusive start/end.
 * Enthalten: INT_MIN/INT_MAX-Fenster (wie gewünscht).
 * Hinweis: Vollbereich INT_MIN..INT_MAX = 2^32 ints = 16 GB – nicht
 * materialisierbar; deshalb Fenster an den Grenzen + grosser Mittelbereich. */
#include "testlib.h"
#include <limits.h>

int *ft_range(int start, int end);

/* Prüft: Anzahl (implizit über Elemente), Anfang, Ende, Mitte, Vollständigkeit
 * bei kleinen Bereichen. */
static void check_range(const char *name, int start, int end, long long expected)
{
    int *r = ft_range(start, end);
    if (r == NULL)
    {
        tl_fail(name, "Rückgabe NULL");
        return;
    }
    long long s = (long long)start, e = (long long)end;
    tl_check_int(name, (long long)r[0], s);
    tl_check_int(name, (long long)r[expected - 1], e);
    /* Mitte: Wert an Index expected/2 ist s +/- expected/2 (Richtung abhaengig) */
    tl_check_int(name, (long long)r[expected / 2],
                 s + ((s <= e) ? (expected / 2) : -(expected / 2)));
    if (expected <= 1000000)
    {
        int ok = 1;
        for (long long i = 0; i < expected; i++)
        {
            long long want = s + ((s <= e) ? i : -i);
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
    check_range("ft_range(1,3)", 1, 3, 3);
    check_range("ft_range(-1,2)", -1, 2, 4);
    check_range("ft_range(0,0)", 0, 0, 1);
    check_range("ft_range(0,-3)", 0, -3, 4);
    check_range("ft_range(-3,3)", -3, 3, 7);
    check_range("ft_range(5,5)", 5, 5, 1);
    check_range("ft_range(INT_MIN, INT_MIN+3)", INT_MIN, INT_MIN + 3, 4);
    check_range("ft_range(INT_MIN, INT_MIN)", INT_MIN, INT_MIN, 1);
    check_range("ft_range(INT_MIN+3, INT_MIN)", INT_MIN + 3, INT_MIN, 4);
    check_range("ft_range(INT_MAX-3, INT_MAX)", INT_MAX - 3, INT_MAX, 4);
    check_range("ft_range(INT_MAX, INT_MAX)", INT_MAX, INT_MAX, 1);
    check_range("ft_range(-100000, 100000)", -100000, 100000, 200001);
    check_range("ft_range(-1000000, 1000000)", -1000000, 1000000, 2000001);
    check_range("ft_range(INT_MIN+1000, INT_MIN+2000)",
                INT_MIN + 1000, INT_MIN + 2000, 1001);
    check_range("ft_range(INT_MAX-2000, INT_MAX-1000)",
                INT_MAX - 2000, INT_MAX - 1000, 1001);
    return tl_summary();
}