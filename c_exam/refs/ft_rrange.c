#include <stdlib.h>
int *ft_rrange(int start, int end)
{
    int n = (end >= start) ? end - start + 1 : start - end + 1;
    int *r = malloc(n * sizeof(int));
    if (!r) return 0;
    for (int i = 0; i < n; i++) r[i] = end - ((end >= start) ? i : -i);
    return r;
}
