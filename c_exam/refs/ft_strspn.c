#include <stddef.h>
size_t ft_strspn(const char *s, const char *accept)
{
    size_t i = 0;
    for (; s[i]; i++) { int found = 0; for (const char *a = accept; *a; a++) if (*a == s[i]) { found = 1; break; } if (!found) break; }
    return i;
}
