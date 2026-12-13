/* Harness: ft_list_remove_if (Level 4, Funktion)
 * void ft_list_remove_if(t_list **begin_list, void *data_ref, int (*cmp)());
 * cmp(void*, void*) -> 0 bei Gleichheit; entfernen nur, wenn cmp==0. */
#include "testlib.h"
#include "types.h"

void ft_list_remove_if(t_list **begin_list, void *data_ref, int (*cmp)(void *, void *));

static int cmp_int(void *a, void *b)
{
    return (*(int *)a == *(int *)b) ? 0 : 1;
}

static t_list *make_int_list(const int *vals, int n)
{
    t_list *head = NULL;
    for (int i = n - 1; i >= 0; i--)
    {
        t_list *node = malloc(sizeof(t_list));
        node->data = malloc(sizeof(int));
        *(int *)node->data = vals[i];
        node->next = head;
        head = node;
    }
    return head;
}

static int list_len(t_list *l)
{
    int n = 0;
    while (l != NULL)
    {
        n++;
        l = l->next;
    }
    return n;
}

static int list_contains(t_list *l, int val)
{
    while (l != NULL)
    {
        if (*(int *)l->data == val)
            return 1;
        l = l->next;
    }
    return 0;
}

int main(void)
{
    /* NULL-Argument darf nicht abstürzen */
    t_list *null_head = NULL;
    ft_list_remove_if(&null_head, NULL, cmp_int);
    tl_check_int("ft_list_remove_if(NULL-Liste)", (long long)(null_head == NULL), 1);

    /* Alle Elemente entfernen */
    int vals1[] = {1, 2, 3};
    t_list *l1 = make_int_list(vals1, 3);
    ft_list_remove_if(&l1, &(int){1}, cmp_int);
    tl_check_int("ft_list_remove_if: 1 Element weg", list_len(l1), 2);
    tl_check_int("ft_list_remove_if: 2 noch da", list_contains(l1, 2), 1);
    tl_check_int("ft_list_remove_if: 3 noch da", list_contains(l1, 3), 1);
    while (l1 != NULL)
    {
        t_list *next = l1->next;
        free(l1->data);
        free(l1);
        l1 = next;
    }

    /* Erstes Element entfernen (Kopfallokation prüfen) */
    int vals2[] = {5, 6, 7};
    t_list *l2 = make_int_list(vals2, 3);
    ft_list_remove_if(&l2, &(int){5}, cmp_int);
    tl_check_int("ft_list_remove_if: Kopf entfernt, Länge 2", list_len(l2), 2);
    tl_check_int("ft_list_remove_if: Kopf ist 6", *(int *)l2->data, 6);
    while (l2 != NULL)
    {
        t_list *next = l2->next;
        free(l2->data);
        free(l2);
        l2 = next;
    }

    /* Nichts entfernen, wenn Vergleich nicht matcht */
    int vals3[] = {1, 2, 3};
    t_list *l3 = make_int_list(vals3, 3);
    ft_list_remove_if(&l3, &(int){99}, cmp_int);
    tl_check_int("ft_list_remove_if: nichts entfernt", list_len(l3), 3);
    while (l3 != NULL)
    {
        t_list *next = l3->next;
        free(l3->data);
        free(l3);
        l3 = next;
    }

    return tl_summary();
}