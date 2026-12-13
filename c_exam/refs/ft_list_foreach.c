#include "types.h"
void ft_list_foreach(t_list *begin_list, void (*f)(void *))
{
    for (t_list *p = begin_list; p; p = p->next)
        f(p->data);
}
