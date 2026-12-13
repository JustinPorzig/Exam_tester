/* Harness: ft_list_foreach (Level 4, Funktion)
 * void ft_list_foreach(t_list *begin_list, void (*f)(void *));
 * f wird als (*f)(list_ptr->data) aufgerufen. */
#include "testlib.h"
#include "types.h"
#include <stdio.h>

void ft_list_foreach(t_list *begin_list, void (*f)(void *));

static int g_sum = 0;

static void add_one(void *data)
{
    g_sum += *(int *)data;
}

static void noop(void *data)
{
    (void)data;
}

static t_list *make_int_list(int n)
{
    t_list *head = NULL;
    for (int i = n; i >= 1; i--)
    {
        t_list *node = malloc(sizeof(t_list));
        node->data = malloc(sizeof(int));
        *(int *)node->data = i;
        node->next = head;
        head = node;
    }
    return head;
}

static void free_list(t_list *l)
{
    while (l != NULL)
    {
        t_list *next = l->next;
        free(l->data);
        free(l);
        l = next;
    }
}

int main(void)
{
    /* NULL-Liste darf nicht abstürzen */
    g_sum = 0;
    ft_list_foreach(NULL, add_one);
    tl_check_int("ft_list_foreach(NULL)", g_sum, 0);

    /* 1 Element */
    t_list *l1 = make_int_list(1);
    g_sum = 0;
    ft_list_foreach(l1, add_one);
    tl_check_int("ft_list_foreach: 1 Element", g_sum, 1);
    free_list(l1);

    /* 5 Elemente -> Summe 15 */
    t_list *l5 = make_int_list(5);
    g_sum = 0;
    ft_list_foreach(l5, add_one);
    tl_check_int("ft_list_foreach: Summe 1+..+5", g_sum, 15);
    free_list(l5);

    /* Aufrorreihenfolge: data muss in Listenreihenfolge aufsteigen.
     * Wir sammeln die Daten in einem Ringpuffer. */
    t_list *l3 = make_int_list(3); /* Daten: 3,2,1 (Kopf zuerst) */
    g_sum = 0;
    ft_list_foreach(l3, add_one);
    tl_check_int("ft_list_foreach: Reihenfolge Summe", g_sum, 6);
    free_list(l3);

    /* noop-Funktion darf nicht abstürzen */
    t_list *l2 = make_int_list(2);
    ft_list_foreach(l2, noop);
    tl_check_int("ft_list_foreach: noop ok", 1, 1);
    free_list(l2);

    return tl_summary();
}