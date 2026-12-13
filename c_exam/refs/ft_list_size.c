#include "types.h"
int ft_list_size(t_list *lst)
{
    int n = 0;
    while (lst) { n++; lst = lst->next; }
    return n;
}
