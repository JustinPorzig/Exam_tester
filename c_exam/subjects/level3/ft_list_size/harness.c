/* Harness: ft_list_size (Level 3, Funktion)
 * t_list aus tester/types.h (next zuerst, data zwe – Pflicht!). */
#include "testlib.h"
#include "types.h"

int ft_list_size(t_list *begin_list);

static t_list *make_list(int n)
{
    t_list *head = NULL;
    for (int i = 0; i < n; i++)
    {
        t_list *node = malloc(sizeof(t_list));
        node->data = (void *)(intptr_t)i;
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
        free(l);
        l = next;
    }
}

int main(void)
{
    tl_check_int("ft_list_size(NULL)", ft_list_size(NULL), 0);

    t_list *l1 = make_list(1);
    tl_check_int("ft_list_size: 1 Element", ft_list_size(l1), 1);
    free_list(l1);

    t_list *l5 = make_list(5);
    tl_check_int("ft_list_size: 5 Elemente", ft_list_size(l5), 5);
    free_list(l5);

    t_list *l100 = make_list(100);
    tl_check_int("ft_list_size: 100 Elemente", ft_list_size(l100), 100);
    free_list(l100);

    return tl_summary();
}