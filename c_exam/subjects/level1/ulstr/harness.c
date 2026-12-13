/* Harness: ulstr (Level 1, Programm)
 * Case umdrehen; Nicht-Buchstaben unverändert. Beispiele + Randfälle. */
#include "testlib.h"

int main(int argc, char **argv)
{
    (void)argc;
    const char *prog = (argc > 1) ? argv[1] : "./candidate";
    char *av[8];

    av[0] = (char *)prog;
    av[1] = (char *)"L'eSPrit nE peUt plUs pRogResSer s'Il staGne et sI peRsIsTent VAnIte et auto-justification.";
    tl_run_prog("ulstr: langer Beispielsatz", prog, av,
                "l'EspRIT Ne PEuT PLuS PrOGrESsER S'iL STAgNE ET Si PErSiStENT vaNiTE ET AUTO-JUSTIFICATION.\n");

    av[1] = (char *)"S'enTOuRer dE sECreT eSt uN sIGnE De mAnQuE De coNNaiSSanCe.  ";
    tl_run_prog("ulstr: trailing spaces", prog, av,
                "s'ENtoUrER De SecREt EsT Un SigNe dE MaNqUe dE COnnAIssANcE.  \n");

    av[1] = (char *)"3:21 Ba  tOut  moUn ki Ka di KE m'en Ka fe fot";
    tl_run_prog("ulstr: Ziffern/Symbole", prog, av,
                "3:21 bA  ToUT  MOuN KI kA DI ke M'EN kA FE FOT\n");

    av[1] = NULL;
    tl_run_prog("ulstr: kein Argument", prog, av, "\n");

    av[1] = (char *)"";
    tl_run_prog("ulstr: \"\"", prog, av, "\n");

    av[1] = (char *)"ABC abc 123";
    tl_run_prog("ulstr: Mischnung", prog, av, "abc ABC 123\n");

    return tl_summary();
}