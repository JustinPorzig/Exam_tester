/* =========================================================================
 * exam.c – Prüfungscontroller für die Rank-02-C-Prüfungsumgebung.
 *
 * Regeln (siehe README.md):
 *   1. 4 Level, pro Level genau 1 Frage (zufällig aus dem Subject-Pool)
 *   2. sequentielle Freischaltung: nächste Frage erst nach Bewertung
 *   3. unendlich viele Versuche pro Level: erst bei RICHTIG geht es weiter
 *   4. 3-Stunden-Gesamttimer für alle 4 Fragen (SIGALRM + Checkpoints)
 *   5. 25 Punkte pro Frage, 100 Punkte gesamt
 *   6. keine Teillösungen: Harness Exit 0 => 25 Punkte, sonst 0
 *
 * Aufruf:  exam <root-dir>   (macht start_exam.sh automatisch)
 * Env:     EXAM_LANG=de|en, EXAM_TIME=<sek>, EXAM_CFLAGS="<flags>",
 *          EXAM_FORCE_LEVEL1..4=<subject-name> (zum Üben/Debuggen)
 * ========================================================================= */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <dirent.h>
#include <time.h>
#include <signal.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <errno.h>

/* Hinweis zu den Kompilierungs-Flags (-Wall -Wextra -Werror, siehe
 * start_exam.sh / tester/Makefile / run_tests.sh):
 * -Wformat-truncation wird hier bewusst singleWarning-relaxt, weil der
 * Controller Dateisystempfade mit festen snprintf-Puffern zusammensetzt
 * (Quell- und Ziel-Puffer gleicher Größe) – GCCs Truncations-Analyse
 * meldet dafür jede Stelle, unabhängig von der Puffergröße. Alle übrigen
 * Warnungen bleiben via -Werror harte Fehler. */
#pragma GCC diagnostic ignored "-Wformat-truncation"

#define DEFAULT_TIME_LIMIT   10800   /* 3 Stunden */
#define DEFAULT_CFLAGS       "-Wall -Wextra -Werror"
#define POINTS_PER_QUESTION  25
#define NUM_LEVELS           4

static const char *g_root = NULL;
static long g_limit = DEFAULT_TIME_LIMIT;
static int g_score = 0;
static int g_levels_done = 0;
static time_t g_start_wall = 0;
static double g_start_mono = 0;
static volatile sig_atomic_t g_time_up = 0;

static double mono_now(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1e9;
}

static double time_left(void)
{
    double left = (double)g_limit - (mono_now() - g_start_mono);
    return (left < 0) ? 0 : left;
}

static void fmt_left(char *buf, size_t n)
{
    long s = (long)time_left();
    snprintf(buf, n, "%02ld:%02ld:%02ld", s / 3600, (s % 3600) / 60, s % 60);
}

/* state/exam.state: start_epoch / limit / score / levels_done / aktuelle
 * Aufgabe – wird vom Live-Timer gelesen. */
static void write_state(const char *current)
{
    char path[4096];
    snprintf(path, sizeof(path), "%s/state/exam.state", g_root);
    FILE *f = fopen(path, "w");
    if (f == NULL)
        return;
    fprintf(f, "%ld\n%ld\n%d\n%d\n%s\n",
            (long)g_start_wall, g_limit, g_score, g_levels_done,
            (current != NULL) ? current : "-");
    fclose(f);
}

static void on_alarm(int sig)
{
    (void)sig;
    g_time_up = 1;
    const char msg[] =
        "\n============================================================\n"
        "⏰  ZEIT ABGELAUFEN! Die 3-Stunden-Frist ist abgelaufen.\n"
        "    Die Prüfung wird beendet. Nicht beantwortete Fragen: 0 Punkte.\n"
        "============================================================\n";
    ssize_t r = write(STDOUT_FILENO, msg, sizeof(msg) - 1);
    (void)r;
    write_state("ZEIT ABGELAUFEN");
    _exit(3);
}

/* Führt einen Shell-Befehl aus und gibt den Exitcode zurück. */
static int run_shell(const char *cmd)
{
    int rc = system(cmd);
    if (rc == -1)
        return -1;
    return WIFEXITED(rc) ? WEXITSTATUS(rc) : -1;
}

static void mkdir_p(const char *path)
{
    char tmp[4096];
    snprintf(tmp, sizeof(tmp), "%s", path);
    size_t len = strlen(tmp);
    if (len > 0 && tmp[len - 1] == '/')
        tmp[len - 1] = '\0';
    for (char *p = tmp + 1; *p; p++)
    {
        if (*p == '/')
        {
            *p = '\0';
            mkdir(tmp, 0755);
            *p = '/';
        }
    }
    mkdir(tmp, 0755);
}

/* gibt die Anzahl der Unterverzeichnisse von dir zurück; füllt names[] */
static int list_subdirs(const char *dir, char names[][256], int max)
{
    DIR *d = opendir(dir);
    if (d == NULL)
        return 0;
    int count = 0;
    struct dirent *ent;
    while ((ent = readdir(d)) != NULL && count < max)
    {
        if (strcmp(ent->d_name, ".") == 0 || strcmp(ent->d_name, "..") == 0)
            continue;
        char full[4096];
        snprintf(full, sizeof(full), "%s/%s", dir, ent->d_name);
        struct stat st;
        if (stat(full, &st) == 0 && S_ISDIR(st.st_mode))
        {
            snprintf(names[count], 256, "%s", ent->d_name);
            count++;
        }
    }
    closedir(d);
    return count;
}

static void print_assignment(const char *lang, const char *dir)
{
    char path[4096];
    snprintf(path, sizeof(path), "%s/assignment_%s.txt", dir, lang);
    FILE *f = fopen(path, "r");
    if (f == NULL)
    {
        printf("(Aufgabe nicht gefunden: %s)\n", path);
        return;
    }
    char line[1024];
    while (fgets(line, sizeof(line), f) != NULL)
        fputs(line, stdout);
    fclose(f);
}
/* Baut die Kandidaten-Datei(en) im Workspace auf, falls nicht vorhanden. */
static void ensure_candidate_files(const char *ws, const char *cand_file)
{
    FILE *f = fopen(cand_file, "r");
    if (f == NULL)
        return;
    char entry[256];
    while (fgets(entry, sizeof(entry), f) != NULL)
    {
        size_t n = strlen(entry);
        while (n > 0 && (entry[n - 1] == '\n' || entry[n - 1] == '\r' ||
                         entry[n - 1] == ' '))
            entry[--n] = '\0';
        if (n == 0 || strchr(entry, '*') != NULL)
            continue; /* Platzhalter wie *.c: Kandidat legt selbst an */
        char path[4096];
        snprintf(path, sizeof(path), "%s/%s", ws, entry);
        if (access(path, F_OK) != 0)
        {
            FILE *nf = fopen(path, "w");
            if (nf != NULL)
                fclose(nf);
        }
    }
    fclose(f);
}

/* Rekursives Löschen von Verzeichnis/Bäumen (für Alte-Versuche-Wipe). */
static void rm_rf(const char *path)
{
    DIR *d = opendir(path);
    if (d != NULL)
    {
        struct dirent *ent;
        while ((ent = readdir(d)) != NULL)
        {
            if (strcmp(ent->d_name, ".") == 0 || strcmp(ent->d_name, "..") == 0)
                continue;
            char child[4096];
            snprintf(child, sizeof(child), "%s/%s", path, ent->d_name);
            rm_rf(child);
        }
        closedir(d);
        rmdir(path);
    }
    else
    {
        unlink(path);
    }
}

/* Löscher alten Prüfungsversuchs beim Start eines NEUEN Durchgangs:
 * state/work/, state/exam.state und state/result_*.txt verschwinden. */
static void wipe_old_attempt(const char *state_dir)
{
    char path[4096];
    snprintf(path, sizeof(path), "%s/work", state_dir);
    rm_rf(path);
    snprintf(path, sizeof(path), "%s/exam.state", state_dir);
    unlink(path);
    int nres = 0;
    DIR *d = opendir(state_dir);
    if (d != NULL)
    {
        struct dirent *ent;
        while ((ent = readdir(d)) != NULL)
        {
            size_t n = strlen(ent->d_name);
            const char *pre = "result_";
            const char *suf = ".txt";
            size_t plen = strlen(pre), slen = strlen(suf);
            if (n >= plen + slen && strncmp(ent->d_name, pre, plen) == 0 &&
                strcmp(ent->d_name + n - slen, suf) == 0)
            {
                char full[4096];
                snprintf(full, sizeof(full), "%s/%s", state_dir, ent->d_name);
                unlink(full);
                nres++;
            }
        }
        closedir(d);
    }
    printf("Alter Prüfungsstand gelöscht (neuer Durchgang): state/work, "
           "state/exam.state, %d Result-Datei(en).\n", nres);
}

/* Bewertet einen Kandidaten.
 * type == "function": harness.c + workspace-SOURCEN together kompiliert.
 * type == "program":  workspace-SOURCEN -> Kandidaten-Binary; harness.c
 *                     separat, Harness bekommt Pfad zum Binary als argv[1].
 * Rückgabe: 1 = bestanden (alle Tests), 0 = nicht bestanden. */
static int grade(const char *ex_dir, const char *type, const char *ws,
                 const char *cflags)
{
    char cmd[8192];
    char harness[4096], test_bin[4096];
    snprintf(harness, sizeof(harness), "%s/harness.c", ex_dir);
    snprintf(test_bin, sizeof(test_bin), "%s/test_bin", ws);

    int rc = 0;
    if (strcmp(type, "program") == 0)
    {
        /* 1) Harness allein kompilieren – muss ohne Kandidaten linken */
        snprintf(cmd, sizeof(cmd),
                 "gcc %s -I\"%s/tester\" -o \"%s\" \"%s\" 2>&1",
                 cflags, g_root, test_bin, harness);
        printf("\n>>> Kompiliere Harness ...\n");
        if (run_shell(cmd) != 0)
        {
            printf(">>> Harness-Kompilierung fehlgeschlagen.\n");
            return 0;
        }
        /* 2) Kandidaten-Programm kompilieren (alle *.c im Workspace) */
        char cand[4096];
        snprintf(cand, sizeof(cand), "%s/candidate", ws);
        snprintf(cmd, sizeof(cmd),
                 "gcc %s -o \"%s\" \"%s\"/*.c 2>&1", cflags, cand, ws);
        printf("\n>>> Kompiliere Kandidaten ...\n");
        if (run_shell(cmd) != 0)
        {
            printf(">>> Kompilierung fehlgeschlagen – 0 Punkte.\n");
            return 0;
        }
        /* 3) Tests fahren */
        snprintf(cmd, sizeof(cmd), "\"%s\" \"%s\"", test_bin, cand);
        rc = run_shell(cmd);
    }
    else /* function */
    {
        /* Harness + Kandidaten Together kompilieren und Link prüfen */
        snprintf(cmd, sizeof(cmd),
                 "gcc %s -I\"%s/tester\" -o \"%s\" \"%s\" \"%s\"/*.c 2>&1",
                 cflags, g_root, test_bin, harness, ws);
        printf("\n>>> Kompiliere Kandidat + Harness ...\n");
        if (run_shell(cmd) != 0)
        {
            printf(">>> Kompilierung fehlgeschlagen – 0 Punkte.\n");
            return 0;
        }
        snprintf(cmd, sizeof(cmd), "\"%s\"", test_bin);
        rc = run_shell(cmd);
    }
    return (rc == 0) ? 1 : 0;
}
static void banner(void)
{
    printf("\n");
    printf("============================================================\n");
    printf("   RANK 02 – C EXAM  (Prüfungsumgebung)\n");
    printf("============================================================\n");
    printf("  Regeln:\n");
    printf("   - 4 Level, pro Level genau 1 Frage (zufällig aus dem Pool)\n");
    printf("   - Die nächste Frage wird erst NACH der Bewertung freigegeben\n");
    printf("   - Unendlich viele Versuche pro Level – erst bei RICHTIG weiter\n");
    printf("   - Gesamttimer: %ld Sekunden für alle 4 Fragen\n", g_limit);
    printf("   - %d Punkte pro Frage, %d gesamt – keine Teillösungen\n",
           POINTS_PER_QUESTION, POINTS_PER_QUESTION * NUM_LEVELS);
    printf("============================================================\n\n");
}

int main(int argc, char **argv)
{
    if (argc < 2)
    {
        fprintf(stderr, "Benutzung: %s <root-dir>\n", argv[0]);
        return 2;
    }
    g_root = argv[1];
    g_start_wall = time(NULL);
    g_start_mono = mono_now();

    const char *env_lang = getenv("EXAM_LANG");
    const char *lang = (env_lang != NULL && env_lang[0] != '\0') ? env_lang : "de";
    const char *env_time = getenv("EXAM_TIME");
    if (env_time != NULL && env_time[0] != '\0')
        g_limit = strtol(env_time, NULL, 10);
    const char *env_cflags = getenv("EXAM_CFLAGS");
    const char *cflags = (env_cflags != NULL && env_cflags[0] != '\0')
                         ? env_cflags : DEFAULT_CFLAGS;

    signal(SIGALRM, on_alarm);
    {
        struct itimerval it;
        it.it_value.tv_sec = g_limit;
        it.it_value.tv_usec = 0;
        it.it_interval.tv_sec = 0;
        it.it_interval.tv_usec = 0;
        setitimer(ITIMER_REAL, &it, NULL);
    }

    char subjects[4096];
    snprintf(subjects, sizeof(subjects), "%s/subjects", g_root);
    char state_dir[4096];
    snprintf(state_dir, sizeof(state_dir), "%s/state", g_root);
    mkdir_p(state_dir);
    wipe_old_attempt(state_dir);
    write_state(NULL);

    srand((unsigned)time(NULL) ^ (unsigned)(getpid() * 2654435761u));
    banner();

    char level_results[NUM_LEVELS][256];
    for (int i = 0; i < NUM_LEVELS; i++)
        snprintf(level_results[i], 256, "-");
    for (int level = 1; level <= NUM_LEVELS; level++)
    {
        if (g_time_up || time_left() <= 0)
        {
            printf("\n⏰ Zeit abgelaufen – verbleibende Fragen: 0 Punkte.\n");
            break;
        }
        char left[32];
        fmt_left(left, sizeof(left));

        char level_dir[4096];
        snprintf(level_dir, sizeof(level_dir), "%s/subjects/level%d", g_root, level);
        static char names[NUM_LEVELS][64][256];
        int n = list_subdirs(level_dir, names[level - 1], 64);
        if (n == 0)
        {
            printf("Keine Subjects in %s – Level %d übersprungen.\n", level_dir, level);
            continue;
        }

        const char *chosen = NULL;
        char force_var[32];
        snprintf(force_var, sizeof(force_var), "EXAM_FORCE_LEVEL%d", level);
        const char *force = getenv(force_var);
        if (force != NULL && force[0] != '\0')
        {
            char check[4096];
            snprintf(check, sizeof(check), "%s/%s", level_dir, force);
            struct stat st;
            if (stat(check, &st) == 0 && S_ISDIR(st.st_mode))
                chosen = force;
            else
                printf("Achtung: %s='%s' nicht gefunden – Zufall.\n", force_var, force);
        }
        if (chosen == NULL)
            chosen = names[level - 1][rand() % n];

        char ex_dir[4096];
        snprintf(ex_dir, sizeof(ex_dir), "%s/%s", level_dir, chosen);
        char type_path[4096];
        snprintf(type_path, sizeof(type_path), "%s/type", ex_dir);
        char type[32] = "function";
        FILE *tf = fopen(type_path, "r");
        if (tf != NULL)
        {
            if (fgets(type, sizeof(type), tf) != NULL)
                type[strcspn(type, "\r\n")] = '\0';
            fclose(tf);
        }

        char cand_file[4096];
        snprintf(cand_file, sizeof(cand_file), "%s/candidate_file", ex_dir);

        printf("\n============================================================\n");
        printf("  LEVEL %d/4 – Aufgabe: %s   (verbleibende Zeit: %s)\n",
               level, chosen, left);
        printf("============================================================\n\n");
        print_assignment(lang, ex_dir);

        char ws[4096];
        snprintf(ws, sizeof(ws), "%s/state/work/level%d/%s", g_root, level, chosen);
        mkdir_p(ws);
        ensure_candidate_files(ws, cand_file);

        printf("\n------------------------------------------------------------\n");
        printf("  Arbeitsverzeichnis : %s\n", ws);
        printf("  Deine Datei(en)    : %s\n", chosen);
        printf("  Typ                : %s\n", type);
        printf("------------------------------------------------------------\n");
        printf("  Code schreiben, dann ENTER = bewerten.  'q'+ENTER = Abbruch.\n");
        printf("  Bei FALSCH: unbegrenzt erneut versuchen – erst bei RICHTIG\n");
        printf("  geht es zum nächsten Level.\n");

        char input[256];
        int abort_exam = 0;
        int timeout_hit = 0;
        int passed = 0;
        int attempts = 0;
        for (;;)
        {
            if (g_time_up || time_left() <= 0)
            {
                printf("\n⏰ Zeit abgelaufen – verbleibende Fragen: 0 Punkte.\n");
                timeout_hit = 1;
                break;
            }
            printf(">>> ");
            fflush(stdout);
            if (fgets(input, sizeof(input), stdin) == NULL)
            {
                abort_exam = 1;
                break;
            }
            {
                size_t l = strlen(input);
                while (l > 0 && (input[l - 1] == '\n' || input[l - 1] == '\r' || input[l - 1] == ' '))
                    input[--l] = '\0';
                if (strcmp(input, "q") == 0 || strcmp(input, "Q") == 0)
                {
                    abort_exam = 1;
                    break;
                }
            }
            passed = grade(ex_dir, type, ws, cflags);
            attempts++;
            if (passed)
            {
                g_score += POINTS_PER_QUESTION;
                g_levels_done++;
                snprintf(level_results[level - 1], 256, "%s: %d/%d Punkte",
                         chosen, POINTS_PER_QUESTION, POINTS_PER_QUESTION);
            }
            write_state(chosen);

            fmt_left(left, sizeof(left));
            printf("\n>>> Bewertung: %s  |  Versuch: %d  |  Gesamt: %d/%d  |  Zeit übrig: %s\n",
                   passed ? "RICHTIG ✓" : "FALSCH ✗",
                   attempts, g_score, POINTS_PER_QUESTION * NUM_LEVELS, left);
            if (passed)
                break;
            printf(">>> FALSCH – Code überarbeiten und ENTER für den nächsten\n");
            printf("    Versuch drücken (unendlich viele Versuche pro Level).\n");
        }
        if (abort_exam)
        {
            printf("\nPrüfung abgebrochen. Verbleibende Fragen: 0 Punkte.\n");
            break;
        }
        if (timeout_hit)
            break;
    }
    /* Ergebnis speichern */
    char result_path[4096];
    time_t now = time(NULL);
    struct tm *tmv = localtime(&now);
    char stamp[64];
    strftime(stamp, sizeof(stamp), "%Y%m%d_%H%M%S", tmv);
    snprintf(result_path, sizeof(result_path), "%s/state/result_%s.txt", g_root, stamp);
    FILE *rf = fopen(result_path, "w");
    if (rf != NULL)
    {
        fprintf(rf, "Rank 02 C Exam – Ergebnis %s\n", stamp);
        for (int i = 0; i < NUM_LEVELS; i++)
            fprintf(rf, "  Level %d: %s\n", i + 1, level_results[i]);
        fprintf(rf, "  GESAMT: %d/%d Punkte\n", g_score, POINTS_PER_QUESTION * NUM_LEVELS);
        fclose(rf);
    }

    printf("\n============================================================\n");
    printf("  PRÜFUNG BEENDET\n");
    for (int i = 0; i < NUM_LEVELS; i++)
        printf("   Level %d: %s\n", i + 1, level_results[i]);
    printf("  GESAMT: %d/%d Punkte\n", g_score, POINTS_PER_QUESTION * NUM_LEVELS);
    printf("  Ergebnis gespeichert in: %s\n", result_path);
    printf("============================================================\n");
    write_state("BEENDET");
    return 0;
}