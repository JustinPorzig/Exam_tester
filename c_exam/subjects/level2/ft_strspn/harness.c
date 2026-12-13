/* Harness: ft_strspn (Level 2, Funktion)
 * Oracle-Test gegen libc strspn. */
#include "testlib.h"
#include <string.h>

size_t ft_strspn(const char *s, const char *accept);

static void case_spn(const char *name, const char *s, const char *accept)
{
    size_t mine = ft_strspn(s, accept);
    size_t ref = strspn(s, accept);
    tl_check_int(name, (long long)mine, (long long)ref);
}

int main(void)
{
    case_spn("ft_strspn: \"aabbc\", \"ab\"", "aabbc", "ab");
    case_spn("ft_strspn: \"abc\", \"\"", "abc", "");
    case_spn("ft_strspn: \"\", \"abc\"", "", "abc");
    case_spn("ft_strspn: leer,leer", "", "");
    case_spn("ft_strspn: alles accept", "aaa", "a");
    case_spn("ft_strspn: nichts accept", "abc", "xyz");
    case_spn("ft_strspn: Buchstaben+Ziffern", "abc123xyz", "abc123");
    case_spn("ft_strspn: \\xff", "\xff" "\xff" "abc", "\xff");
    return tl_summary();
}