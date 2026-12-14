#include "types.h"
#include <stdlib.h>
void ft_list_remove_if(t_list **begin_list, void *data_ref, int (*cmp)(void *, void *))
{
    if (!begin_list || !*begin_list) return;
    t_list **cur = begin_list;
    while (*cur)
    {
        t_list *node = *cur;
        if (cmp(node->data, data_ref) == 0)
        {
            *cur = node->next;
            free(node->data);
            free(node);
        }
        else
            cur = &((*cur)->next);
    }
}
