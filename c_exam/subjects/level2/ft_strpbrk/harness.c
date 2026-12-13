/* Harness: ft_strpbrk (Level 2, Funktion)
 * Oracle-Test gegen libc strpbrk: gefunden-Status + Rest der Zeichenkette. */
#include "testlib.h"
#include <string.h>

char *ft_strpbrk(const char *s1, const char *s2);

static void case_pbrk(const char *name, const char *s1, const char *s2)
{
    char *mine = ft_strpbrk(s1, s2);
    char *ref = (char *)strpbrk(s1, s2);
    if ((mine == NULL) != (ref == NULL))
        tl_fail(name, "NULL-Status weicht ab");
    else if (mine == NULL)
        tl_ok(name);
    else
        tl_check_str(name, mine, ref);
}

int main(void)
{
    case_pbrk("ft_strpbrk: \"hello world\", \"lo\"", "hello world", "lo");
    case_pbrk("ft_strpbrk: Treffer am Anfang", "abcdef", "fac");
    case_pbrk("ft_strpbrk: kein Treffer", "abc", "xyz");
    case_pbrk("ft_strpbrk: s2 leer", "abc", "");
    case_pbrk("ft_strpbrk: s1 leer", "", "abc");
    case_pbrk("ft_strpbrk: Satzzeichen", "foo,bar;baz", ",;");
    case_pbrk("ft_strpbrk: \\xff", "\xff" "\x01" "abc", "\x01" "\xff");
    return tl_summary();
}