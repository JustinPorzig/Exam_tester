/* Harness: sort_int_tab (Level 4, Funktion)
 * void sort_int_tab(int *tab, unsigned int size); aufsteigend, in-place. */
#include "testlib.h"
#include <stdlib.h>

void sort_int_tab(int *tab, unsigned int size);

static void check_sorted(const char *name, int *tab, unsigned int size)
{
    long long sum_before = 0;
    for (unsigned int i = 0; i < size; i++)
        sum_before += tab[i];

    sort_int_tab(tab, size);

    int ok = 1;
    for (unsigned int i = 1; i < size; i++)
        if (tab[i] < tab[i - 1])
            ok = 0;
    tl_check_int(name, ok, 1);

    /* Multiset-Erhalt (Duplikate bleiben): Summe muss identisch bleiben */
    long long sum_after = 0;
    for (unsigned int i = 0; i < size; i++)
        sum_after += tab[i];
    tl_check_int(name, sum_after, sum_before);
    free(tab);
}

int main(void)
{
    int *t1 = malloc(sizeof(int) * 5);
    t1[0] = 3; t1[1] = 1; t1[2] = 2; t1[3] = 0; t1[4] = 4;
    check_sorted("sort_int_tab: 5 Elemente", t1, 5);

    int *t2 = malloc(sizeof(int) * 1);
    t2[0] = 7;
    check_sorted("sort_int_tab: 1 Element", t2, 1);

    int *t3 = malloc(sizeof(int) * 2);
    t3[0] = 5; t3[1] = 5;
    check_sorted("sort_int_tab: Duplikate", t3, 2);

    int *t4 = malloc(sizeof(int) * 3);
    t4[0] = -3; t4[1] = 0; t4[2] = -100;
    check_sorted("sort_int_tab: negativ", t4, 3);

    int *t5 = malloc(sizeof(int) * 10);
    for (int i = 0; i < 10; i++)
        t5[i] = 10 - i;
    check_sorted("sort_int_tab: absteigend", t5, 10);

    int *t6 = malloc(sizeof(int) * 100);
    for (int i = 0; i < 100; i++)
        t6[i] = (i * 37) % 100;
    check_sorted("sort_int_tab: 100 Elemente", t6, 100);

    return tl_summary();
}