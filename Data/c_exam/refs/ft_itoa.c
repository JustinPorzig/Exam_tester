#include <stdlib.h>
static int nb_len(long v)
{
    int n = (v < 0) ? 2 : 1;
    v = (v < 0) ? -v : v;
    while (v >= 10) { v /= 10; n++; }
    return n;
}
char *ft_itoa(int nbr)
{
    long v = nbr;
    int len = nb_len(v);
    char *s = malloc(sizeof(char) * (len + 1));
    if (!s) return NULL;
    s[len] = '\0';
    long av = (v < 0) ? -v : v;
    int i = len - 1;
    if (av == 0) s[0] = '0';
    while (av > 0) { s[i--] = '0' + (av % 10); av /= 10; }
    if (v < 0) s[0] = '-';
    return s;
}
