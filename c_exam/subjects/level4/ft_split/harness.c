/* Harness: ft_split (Level 4, Funktion)
 * char **ft_split(char *str); NULL-terminierte Wortliste. */
#include "testlib.h"

char **ft_split(char *str);

static void check_split(const char *name, char *str, const char **expect, int n)
{
    char **res = ft_split(str);
    if (res == NULL)
    {
        tl_fail(name, "Rückgabe NULL");
        return;
    }
    for (int i = 0; i < n; i++)
        tl_check_str(name, res[i], expect[i]);
    tl_check_int(name, (long long)(res[n] == NULL), 1); /* NULL-Terminator */
    for (int i = 0; res != NULL && res[i] != NULL; i++)
        free(res[i]);
    free(res);
}

int main(void)
{
    const char *exp1[] = {"abc", "def", "ghi"};
    check_split("ft_split: simple", (char *)"abc def ghi", exp1, 3);

    const char *exp2[] = {"1", "2", "3"};
    check_split("ft_split: Ziffern", (char *)"1 2 3", exp2, 3);

    const char *exp3[] = {"Lorem", "ipsum"};
    check_split("ft_split: kein Trenner", (char *)"Lorem ipsum", exp3, 2);

    const char *exp4[] = {"a"};
    check_split("ft_split: Einzelwort", (char *)"a", exp4, 1);

    /* Tabs/Newlines als Trenner */
    const char *exp5[] = {"one", "two", "three"};
    check_split("ft_split: Tabs/Newlines", (char *)"one\ttwo\nthree", exp5, 3);

    /* Mehrere Trenner -> keine leeren Worte */
    const char *exp6[] = {"hello", "world"};
    check_split("ft_split: Mehrfach-Trenner", (char *)"hello   world", exp6, 2);

    const char *exp7[] = {"x", "y", "z"};
    check_split("ft_split: führende Trenner", (char *)"   x   y   z", exp7, 3);

    /* Leerer String -> {NULL} (oder NULL zurück; beides akzeptiert) */
    char **res = ft_split((char *)"");
    tl_check_int("ft_split: leer -> NULL-Terminator",
                 (long long)(res == NULL || res[0] == NULL), 1);
    free(res);

    return tl_summary();
}