#include <stdlib.h>
static int is_sep(char c) { return c == ' ' || c == '\t' || c == '\n'; }
char **ft_split(char *str)
{
    if (!str) return NULL;
    int n = 0;
    for (char *p = str; *p; p++)
        if (!is_sep(*p) && (p == str || is_sep(*(p - 1)))) n++;
    char **res = malloc(sizeof(char *) * (n + 1));
    if (!res) return NULL;
    int idx = 0;
    char *p = str;
    while (*p)
    {
        if (is_sep(*p)) { p++; continue; }
        char *start = p;
        while (*p && !is_sep(*p)) p++;
        size_t len = (size_t)(p - start);
        char *w = malloc(len + 1);
        if (!w) return NULL;
        for (size_t i = 0; i < len; i++) w[i] = start[i];
        w[len] = '\0';
        res[idx++] = w;
    }
    res[idx] = NULL;
    return res;
}
