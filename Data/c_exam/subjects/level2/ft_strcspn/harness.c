/* Harness: ft_strcspn (Level 2, Funktion)
 * Oracle-Test gegen libc strcspn (muss Verhalten exakt reproduzieren). */
#include "testlib.h"
#include <string.h>

size_t ft_strcspn(const char *s, const char *reject);

static void case_spn(const char *name, const char *s, const char *reject)
{
    size_t mine = ft_strcspn(s, reject);
    size_t ref = strcspn(s, reject);
    tl_check_int(name, (long long)mine, (long long)ref);
}

int main(void)
{
    case_spn("ft_strcspn: \"hello world\", \"lo\"", "hello world", "lo");
    case_spn("ft_strcspn: \"abcdef\", \"cf\"", "abcdef", "cf");
    case_spn("ft_strcspn: leer", "", "abc");
    case_spn("ft_strcspn: reject leer", "abc", "");
    case_spn("ft_strcspn: s leer", "", "");
    case_spn("ft_strcspn: alles reject", "aaa", "a");
    case_spn("ft_strcspn: nichts reject", "abc", "xyz");
    case_spn("ft_strcspn: Satzzeichen", "Hello, world!", " ,!");
    case_spn("ft_strcspn: Ziffern", "abc123def", "123");
    case_spn("ft_strcspn: \\xff", "\xff" "\x01" "abc", "abc");
    return tl_summary();
}