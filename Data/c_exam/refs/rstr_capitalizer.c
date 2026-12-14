#include <unistd.h>
/* rstr_capitalizer: letztes Buchstaben-Zeichen jedes Wortes GROSS,
 * alle anderen Buchstaben klein; Spaces/Tabs bleiben erhalten. */
static int is_letter(char c)
{
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z');
}
int main(int argc, char **argv)
{
    for (int i = 1; i < argc; i++)
    {
        char *s = argv[i];
        for (;;)
        {
            char *p = s;
            while (*p != 0 && *p != ' ' && *p != '\t')
                p++;
            /* Wort [s, p): letztes Buchstaben-Zeichen gross, Rest klein */
            char *last = p - 1;
            while (last >= s && !is_letter(*last))
                last--;
            for (char *q = s; q < p; q++)
            {
                char c = *q;
                if (q == last)
                {
                    if (c >= 'a' && c <= 'z') c -= 32;
                }
                else if (c >= 'A' && c <= 'Z')
                    c += 32;
                write(1, &c, 1);
            }
            if (*p == 0) break;
            /* Trenner unverändert ausgeben */
            while (*p == ' ' || *p == '\t')
            {
                write(1, p, 1);
                p++;
            }
            s = p;
        }
        write(1, "\n", 1);
    }
    if (argc == 1) write(1, "\n", 1);
    return 0;
}
