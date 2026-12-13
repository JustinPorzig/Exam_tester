#include <stddef.h>
size_t ft_strcspn(const char *s, const char *reject)
{
    size_t i = 0;
    for (; s[i]; i++) { int found = 0; for (const char *r = reject; *r; r++) if (*r == s[i]) { found = 1; break; } if (found) break; }
    return i;
}
