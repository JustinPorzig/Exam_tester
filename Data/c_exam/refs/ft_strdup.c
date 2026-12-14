#include <stdlib.h>
char *ft_strdup(char *s)
{
    int n = 0; while (s[n]) n++;
    char *d = malloc(n + 1);
    if (!d) return 0;
    for (int i = 0; i <= n; i++) d[i] = s[i];
    return d;
}
