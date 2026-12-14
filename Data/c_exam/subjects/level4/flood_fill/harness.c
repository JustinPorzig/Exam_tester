/* Harness: flood_fill (Level 4, Funktion)
 * void flood_fill(char **tab, t_point size, t_point begin);
 * füllt zusammenhängende Zone (4-Richtung) mit 'F'. */
#include "testlib.h"
#include "types.h"

void flood_fill(char **tab, t_point size, t_point begin);

static char **make_area(int rows, int cols, const char **rows_text)
{
    char **tab = malloc(sizeof(char *) * rows);
    for (int i = 0; i < rows; i++)
    {
        tab[i] = malloc(sizeof(char) * (cols + 1));
        memset(tab[i], ' ', cols);
        tab[i][cols] = '\0';
        for (int j = 0; j < cols && rows_text[i][j]; j++)
            tab[i][j] = rows_text[i][j];
    }
    return tab;
}

static void free_area(char **tab, int rows)
{
    for (int i = 0; i < rows; i++)
        free(tab[i]);
    free(tab);
}

static int area_equal(char **tab, int rows, int cols, const char **expect)
{
    for (int i = 0; i < rows; i++)
        if (strncmp(tab[i], expect[i], cols) != 0)
            return 0;
    return 1;
}

int main(void)
{
    t_point size3 = {.x = 5, .y = 1};

    /* Test 1: einfaches Ein-Zellen-Feld, Mitte */
    {
        const char *rows[] = {"  "};
        char **tab = make_area(1, 5, rows);
        t_point begin = {.x = 2, .y = 0};
        flood_fill(tab, size3, begin);
        const char *exp[] = {"FFFFF"};
        tl_check_int("flood_fill: 1x5 alles ' ' -> FFFFF", area_equal(tab, 1, 5, exp), 1);
        free_area(tab, 1);
    }

    /* Test 2: Zone mit Rand – vertikale Verbindung über Mitte */
    {
        const char *rows[] = {"a a", "aaa", "a a"};
        char **tab = make_area(3, 3, rows);
        t_point begin = {.x = 0, .y = 0};
        t_point sz = {.x = 3, .y = 3};
        flood_fill(tab, sz, begin);
        /* (0,0)->(1,0..2)->(0,2) und (2,0),(2,2) über Mitte */
        const char *exp[] = {"F F", "FFF", "F F"};
        tl_check_int("flood_fill: Zone mit Verbindung", area_equal(tab, 3, 3, exp), 1);
        free_area(tab, 3);
    }

    /* Test 3: diagonal zählt NICHT */
    {
        const char *rows[] = {"a ", " a"};
        char **tab = make_area(2, 2, rows);
        t_point begin = {.x = 0, .y = 0};
        flood_fill(tab, (t_point){.x = 2, .y = 2}, begin);
        const char *exp[] = {"F ", " a"};
        tl_check_int("flood_fill: diagonal wird NICHT gefüllt", area_equal(tab, 2, 2, exp), 1);
        free_area(tab, 2);
    }

    /* Test 4: geschlossene Zone bleibt erhalten */
    {
        const char *rows[] = {"aaa", "aba", "aaa"};
        char **tab = make_area(3, 3, rows);
        t_point begin = {.x = 0, .y = 0};
        flood_fill(tab, (t_point){.x = 3, .y = 3}, begin);
        const char *exp[] = {"FFF", "FbF", "FFF"};
        tl_check_int("flood_fill: Ring gefüllt, Mitte bleibt", area_equal(tab, 3, 3, exp), 1);
        free_area(tab, 3);
    }

    return tl_summary();
}