#include "list.h"
#include <stdlib.h>
static int count(t_list *l) { int n = 0; while (l) { n++; l = l->next; } return n; }
t_list *sort_list(t_list *lst, int (*cmp)(int, int))
{
    if (!lst) return NULL;
    int n = count(lst);
    int *vals = malloc(sizeof(int) * (n ? n : 1));
    int i = 0;
    for (t_list *p = lst; p; p = p->next) vals[i++] = *(int *)p->data;
    for (int a = 0; a + 1 < n; a++)
        for (int b = 0; b + 1 < n - a; b++)
            if (!cmp(vals[b], vals[b + 1]))
            {
                int t = vals[b]; vals[b] = vals[b + 1]; vals[b + 1] = t;
            }
    i = 0;
    for (t_list *p = lst; p; p = p->next) *(int *)p->data = vals[i++];
    free(vals);
    return lst;
}
