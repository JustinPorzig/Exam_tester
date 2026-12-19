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
 * Aufruf:  exam <root-dir>   (macht start.sh automatisch)
 * Env:     EXAM_LANG=de|en, EXAM_TIME=<sek>, EXAM_CFLAGS="<flags>",
 *          EXAM_FORCE_LEVEL1..4=<subject-name> (zum Üben/Debuggen),
 *          EXAM_CLEAR_SCREEN=0 (Screen-Clear pro Level abschalten),
 *          NO_COLOR (Farben aus),
 *          EXAM_WORK_ROOT=<dir> (Ablage für Kandidaten-Code; start.sh
 *          setzt <repo>/WORK/<exam>, Fallback ohne Env: <root>/state/work)
 *          EXAM_GRADE_TIMEOUT=<sec> (Timeout je Bewertungslauf, Default 120)
 *
 * Fehler-Analyse: jedes Bewertungs-Ereignis hängt eine Zeile an
 * <repo>/state/analytics/c_events.md an (append-only; nach jedem Exam
 * werden gleiche Zeilen zu einer Nx-Zeile verdichtet; Aggregator:
 * tools/error_report.py → state/reports/c_exam_errors.md). Streak-Regel:
 * ≥10× richtig in Folge ohne Fehler → Subject wird ~10× seltener
 * gestellt (Auswahl-Gewicht × MATURE_FACTOR).
 * ========================================================================= */
/* clock_gettime/CLOCK_MONOTONIC auch unter strikt -std=c99 verfügbar machen */
#ifndef _POSIX_C_SOURCE
#define _POSIX_C_SOURCE 200809L
#endif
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
#include <ctype.h>
#include <errno.h>

/* Hinweis zu den Kompilierungs-Flags (-Wall -Wextra -Werror, siehe
 * start.sh / tester/Makefile / run_tests.sh):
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
/* Ablage für den Kandidaten-Code (EXAM_WORK_ROOT) – wird in main() gesetzt. */
static const char *g_work_root = NULL;
static long g_limit = DEFAULT_TIME_LIMIT;
static int g_score = 0;
static int g_levels_done = 0;
static time_t g_start_wall = 0;
static double g_start_mono = 0;
static volatile sig_atomic_t g_time_up = 0;
/* Ctrl+C: Flag setzen; die Rückfrage erfolgt in der Hauptschleife. */
static volatile sig_atomic_t g_sigint = 0;
/* Timeout pro Bewertungslauf in Sekunden (Env EXAM_GRADE_TIMEOUT). */
static long g_grade_timeout = 120;
/* UI-Sprache: 0 = Deutsch, 1 = Englisch – wird in main() aus EXAM_LANG gesetzt. */
static int g_lang_en = 0;
/* Wählt einen UI-Text zur Laufzeit (Deutsch/Englisch). */
#define TR(de, en) (g_lang_en ? (en) : (de))

/* UX-Flags (in main() gesetzt): Farbe nur bei TTY ohne NO_COLOR,
 * Screen-Clear pro Level (ab Level 2). */
static int g_color = 0;
static int g_clear = 0;
/* Fehler-Analyse (append-only Ereignis-Log) – siehe tools/error_report.py. */
static char g_events_path[8192];
static char g_suite[256];
#define MATURE_STREAK 10   /* Serien ohne Fehler → Gewicht × MATURE_FACTOR */
#define MATURE_FACTOR 0.1  /* Auswahl-Gewicht für gemeisterte Subjects */
/* Titel + Tabellen-Kopf/-Trennzeile des Ereignis-Logs (Markdown-Tabelle;
 * Parser überspringen '#'/Leerzeilen sowie Kopf-/Trennzeilen: deren erste
 * Zelle ist der Spaltenname ('time'/'epoch') oder besteht nur aus '-'). */
#define LOG_HEADER "# Event log – C exam (append-only; identical rows are compacted to an Nx row after each exam)"
#define LOG_TABLE      "| time | suite | level | subject | result | reason |"
#define LOG_TABLE_SEP  "| --- | --- | --- | --- | --- | --- |"

/* Result → Anzeigeform mit Status-Icon (Datei-Form des Logs). Der Parser
 * entfernt das Icon wieder, interne Vergleiche nutzen Klartext-Werte. */
static const char *res_display(const char *r)
{
    if (r == NULL)
        return "-";
    if (strcmp(r, "PASS") == 0)
        return "✅ PASS";
    if (strcmp(r, "FAIL") == 0)
        return "❌ FAIL";
    if (strcmp(r, "TIMEOUT") == 0)
        return "⏰ TIMEOUT";
    if (strcmp(r, "EXAM_END") == 0)
        return "🏁 EXAM_END";
    return r;
}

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
 * Aufgabe – Laufzeit-Info für Monitoring/Debug (kein Shell-Konsument). */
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
    const char *msg =
        TR("\n============================================================\n"
           "⏰  ZEIT ABGELAUFEN! Die 3-Stunden-Frist ist abgelaufen.\n"
           "    Die Prüfung wird beendet. Nicht beantwortete Fragen: 0 Punkte.\n"
           "============================================================\n",
           "\n============================================================\n"
           "⏰  TIME'S UP! The time limit has expired.\n"
           "    The exam is being terminated. Unanswered questions: 0 points.\n"
           "============================================================\n");
    ssize_t r = write(STDOUT_FILENO, msg, strlen(msg));
    (void)r;
    write_state(TR("ZEIT ABGELAUFEN", "TIME'S UP"));
    _exit(3);
}

/* Ctrl+C: nur ein Flag setzen – die Rückfrage ("Wirklich abbrechen?")
 * erledigt die Hauptschleife, nicht der Signal-Handler. */
static void on_sigint(int sig)
{
    (void)sig;
    g_sigint = 1;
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
        printf(TR("(Aufgabe nicht gefunden: %s)\n",
                  "(Assignment not found: %s)\n"), path);
        return;
    }
    char line[1024];
    while (fgets(line, sizeof(line), f) != NULL)
        fputs(line, stdout);
    fclose(f);
}
/* Optionale Gewicht-Datei pro Subject (1 = Default); Grundlage für die
 * gewählte Zufallsauswahl im C-Prüfer. */
static int read_weight(const char *path)
{
    FILE *f = fopen(path, "r");
    if (f == NULL)
        return 1;
    int w = 1;
    if (fscanf(f, "%d", &w) != 1 || w < 1)
        w = 1;
    fclose(f);
    return w;
}

/* Zerlegt ein reason-Feld mit Nx-Zähler ("8x foo" bzw. "8x"): liefert die
 * Anzahl und setzt *base_out auf den Basis-Grund (ohne Zähler: 1, Basis =
 * Original). */
static long count_prefix(const char *s, const char **base_out)
{
    char *end = NULL;
    long n = strtol(s, &end, 10);
    if (end != s && *end == 'x')
    {
        *base_out = end + 1;
        if (**base_out == ' ')
            *base_out += 1;
        return (n > 0) ? n : 1;
    }
    *base_out = s;
    return 1;
}

/* true, wenn s nur aus Ziffern besteht (Legacy-epoch-Feld einer Datenzeile;
 * wird beim Verdichten in ein lesbares Zeit-Feld umgewandelt). */
static int is_epoch(const char *s)
{
    if (*s == '\0')
        return 0;
    for (; *s != '\0'; s++)
        if (*s < '0' || *s > '9')
            return 0;
    return 1;
}

/* true für "Möbel"-Zellen der ersten Spalte: leer, Spaltenname
 * ('time'/'epoch') oder nur Bindestriche (Trennzeile). */
static int is_furniture(const char *s)
{
    if (*s == '\0')
        return 1;
    if (strcmp(s, "time") == 0 || strcmp(s, "epoch") == 0)
        return 1;
    for (; *s != '\0'; s++)
        if (*s != '-')
            return 0;
    return 1;
}

/* Entfernt ein vorangestelltes Status-Icon aus dem result-Feld
 * ("✅ PASS" → "PASS"); interne Werte bleiben so Klartext. */
static void strip_icon(char *s)
{
    char *p = s;
    while (*p != '\0' && (unsigned char)*p > 127)
        p++;
    while (*p == ' ')
        p++;
    if (p != s)
        memmove(s, p, strlen(p) + 1);
}

/* Zerlegt eine Ereignis-Log-Zeile in 6 Felder (0=time 1=suite 2=level
 * 3=subject 4=result 5=reason). Akzeptiert das Markdown-Tabellen-Format
 * ('|'-getrennt, Zellen werden getrimmt) sowie das Legacy-Tab-Format.
 * Leerzeilen, Kommentarzeilen ('#'), Tabellen-Kopf/-Trennzeilen und
 * unvollständige Zeilen liefern 0. Das result-Feld wird auf den
 * Klartext-Wert bereinigt (Status-Icon entfernt). */
static int parse_log_line(char *line, char *fields[6])
{
    line[strcspn(line, "\r\n")] = '\0';
    char *p = line;
    while (*p == ' ' || *p == '\t')
        p++;
    if (*p == '\0' || *p == '#')
        return 0;
    int pipe_fmt = (*p == '|');
    char delim = pipe_fmt ? '|' : '\t';
    char *tok = p;
    if (pipe_fmt)
    {
        /* äussere strukturierende '|' entfernen ("| a | b |" → " a | b ") */
        tok++;
        size_t plen = strlen(tok);
        if (plen > 0 && tok[plen - 1] == '|')
            tok[--plen] = '\0';
    }
    int nf = 0;
    while (nf < 6)
    {
        fields[nf++] = tok;
        char *t = strchr(tok, delim);
        if (t == NULL)
            break;
        *t = '\0';
        tok = t + 1;
    }
    if (nf < 6)
        return 0;
    if (pipe_fmt)
    {
        /* Zellen trimmen (rechts in place, links per Pointer-Vorschub) */
        for (int i = 0; i < 6; i++)
        {
            char *cell = fields[i];
            size_t len = strlen(cell);
            while (len > 0 && (cell[len - 1] == ' ' || cell[len - 1] == '\t'))
                cell[--len] = '\0';
            while (*cell == ' ' || *cell == '\t')
                cell++;
            fields[i] = cell;
        }
    }
    if (is_furniture(fields[0]))
        return 0;
    strip_icon(fields[4]);
    return 6;
}

/* Schreibt eine (verdichtete) Ereignis-Zeile als Markdown-Tabellenzeile:
 * count > 1 → "Nx"-Zähler im reason-Feld ("8x foo" bzw. "8x" bei leerem
 * Grund). Das result-Feld erscheint mit Status-Icon (res_display). */
static void write_run_line(FILE *out, const char *tstr, const char *suite,
                           const char *level, const char *subject,
                           const char *result, long count, const char *base)
{
    if (count > 1)
        fprintf(out, "| %s | %s | %s | %s | %s | %ldx%s%s |\n", tstr, suite,
                level, subject, res_display(result), count,
                (base[0] != '\0') ? " " : "", base);
    else
        fprintf(out, "| %s | %s | %s | %s | %s | %s |\n", tstr, suite, level,
                subject, res_display(result), base);
}

/* Verdichtet ein Ereignis-Log zeilenweise: gleiche aufeinanderfolgende Zeilen
 * (suite/level/subject/result/grund) → eine Zeile mit Nx-Zähler (Anzahl =
 * Summe, Zeit = erste des Laufs). Legacy-epoch-Zahlen werden dabei in
 * lesbare Zeit-Felder umgewandelt. Schreibt nach out_path als Markdown-
 * Tabelle (inkl. Titel + Tabellen-Kopf). Best effort – wirft nie in die
 * Prüfung. */
static void compact_file(const char *in_path, const char *out_path)
{
    FILE *in = fopen(in_path, "r");
    if (in == NULL)
        return;
    FILE *out = fopen(out_path, "w");
    if (out == NULL)
    {
        fclose(in);
        return;
    }
    fputs(LOG_HEADER "\n\n" LOG_TABLE "\n" LOG_TABLE_SEP "\n", out);
    char p_epoch[32] = "", p_suite[256] = "", p_level[64] = "";
    char p_subject[256] = "", p_result[16] = "", p_base[512] = "";
    long p_count = 0;
    char line[4200];
    while (fgets(line, sizeof(line), in) != NULL)
    {
        /* Spalten: 0=time 1=suite 2=level 3=subject 4=result 5=reason */
        char *fields[6] = {NULL};
        if (parse_log_line(line, fields) == 0)
            continue;
        const char *base = NULL;
        long cnt = count_prefix(fields[5], &base);
        int same = (p_count > 0 &&
                    strcmp(p_suite, fields[1]) == 0 &&
                    strcmp(p_level, fields[2]) == 0 &&
                    strcmp(p_subject, fields[3]) == 0 &&
                    strcmp(p_result, fields[4]) == 0 &&
                    strcmp(p_base, base) == 0);
        if (same)
        {
            p_count += cnt;
            continue;
        }
        if (p_count > 0)
            write_run_line(out, p_epoch, p_suite, p_level, p_subject,
                           p_result, p_count, p_base);
        /* Legacy-epoch-Zahlen in lesbare Zeit-Felder umwandeln */
        if (is_epoch(fields[0]))
        {
            time_t t = (time_t)atol(fields[0]);
            struct tm *tmv = localtime(&t);
            strftime(p_epoch, sizeof(p_epoch), "%Y-%m-%d %H:%M:%S", tmv);
        }
        else
            snprintf(p_epoch, sizeof(p_epoch), "%s", fields[0]);
        snprintf(p_suite, sizeof(p_suite), "%s", fields[1]);
        snprintf(p_level, sizeof(p_level), "%s", fields[2]);
        snprintf(p_subject, sizeof(p_subject), "%s", fields[3]);
        snprintf(p_result, sizeof(p_result), "%s", fields[4]);
        snprintf(p_base, sizeof(p_base), "%s", base);
        p_count = cnt;
    }
    if (p_count > 0)
        write_run_line(out, p_epoch, p_suite, p_level, p_subject,
                       p_result, p_count, p_base);
    fclose(in);
    fclose(out);
}

/* Verdichtet g_events_path (tmp + rename). Best effort. */
static void compact_log(void)
{
    if (g_events_path[0] == '\0')
        return;
    char tmp[8192];
    snprintf(tmp, sizeof(tmp), "%s.tmp", g_events_path);
    compact_file(g_events_path, tmp);
    if (rename(tmp, g_events_path) != 0)
        remove(tmp);
}

/* Setzt Pfad + Name des Ereignis-Logs (einmal in main() aufrufen).
 * Log: <repo>/state/analytics/c_events.md (append-only; wird von
 * tools/error_report.py zu state/reports/c_exam_errors.md verdichtet).
 * Migriert ein Legacy-Log (c_events.tsv) einmalig nach c_events.md. */
static void init_analytics(void)
{
    const char *base = strrchr(g_root, '/');
    snprintf(g_suite, sizeof(g_suite), "%s", (base != NULL) ? base + 1 : g_root);
    char dir[8192];
    snprintf(dir, sizeof(dir), "%s/../../state/analytics", g_root);
    mkdir_p(dir);
    snprintf(g_events_path, sizeof(g_events_path),
             "%s/../../state/analytics/c_events.md", g_root);
    char legacy[8192];
    snprintf(legacy, sizeof(legacy),
             "%s/../../state/analytics/c_events.tsv", g_root);
    struct stat lst;
    if (stat(legacy, &lst) == 0 && S_ISREG(lst.st_mode))
    {
        compact_file(legacy, g_events_path);
        remove(legacy);
    }
}

/* hängt eine Ereignis-Zeile an: time, suite, level, subject, result,
 * reason (Markdown-Tabellenzeile; '|' im Grund wird zu ' '; das result-Feld
 * bekommt sein Status-Icon; Best effort – wirft nie in die Prüfung). */
static void record_event(const char *subject, const char *level,
                        const char *result, const char *reason)
{
    if (g_events_path[0] == '\0')
        return;
    struct stat st;
    int fresh = (stat(g_events_path, &st) != 0);
    FILE *f = fopen(g_events_path, "a");
    if (f == NULL)
        return;
    if (fresh)
        fputs(LOG_HEADER "\n\n" LOG_TABLE "\n" LOG_TABLE_SEP "\n", f);
    char clean[512];
    size_t j = 0;
    size_t i = 0;
    if (reason != NULL)
    {
        for (; reason[i] != '\0' && i < 300; i++)
        {
            unsigned char c = (unsigned char)reason[i];
            clean[j++] = (c == '\t' || c == '\n' || c == '\r' || c == '|')
                         ? ' ' : (char)c;
        }
    }
    clean[j] = '\0';
    time_t now = time(NULL);
    struct tm *tmv = localtime(&now);
    char tstr[32];
    strftime(tstr, sizeof(tstr), "%Y-%m-%d %H:%M:%S", tmv);
    fprintf(f, "| %s | %s | %s | %s | %s | %s |\n", tstr,
            (g_suite[0] != '\0') ? g_suite : "-",
            (level != NULL) ? level : "-",
            (subject != NULL) ? subject : "-",
            (result != NULL) ? res_display(result) : "-", clean);
    fclose(f);
}

/* Aktuelle Serie für `subject`: aufeinanderfolgende PASS-Ereignisse am
 * Ende des Logs (FAIL/TIMEOUT setzt auf 0 zurück). 0 falls kein Log. */
static int streak_of(const char *subject)
{
    if (g_events_path[0] == '\0')
        return 0;
    FILE *f = fopen(g_events_path, "r");
    if (f == NULL)
        return 0;
    char line[2048];
    int run = 0;
    while (fgets(line, sizeof(line), f) != NULL)
    {
        /* Spalten: 0=time 1=suite 2=level 3=subject 4=result 5=reason */
        char *fields[6];
        if (parse_log_line(line, fields) == 0)
            continue;
        if (strcmp(fields[3], subject) == 0)
        {
            if (strcmp(fields[4], "PASS") == 0)
            {
                /* Nx-Zähler verdichteter Zeilen mitzählen */
                const char *base = NULL;
                long cnt = count_prefix(fields[5], &base);
                (void)base;
                run += (int)cnt;
            }
            else if (strcmp(fields[4], "FAIL") == 0 ||
                     strcmp(fields[4], "TIMEOUT") == 0)
                run = 0;
        }
    }
    fclose(f);
    return run;
}

/* Fügt einen Eintrag zur kleinen Dedup-Liste hinzu (max. 3, keine doppelten
 * Tokens – gleiche Fehlergründe sollen sich nicht selbst überschreiben). */
static void add_unique(char list[3][96], int *n, const char *s)
{
    if (*n >= 3)
        return;
    for (int i = 0; i < *n; i++)
        if (strcmp(list[i], s) == 0)
            return;
    snprintf(list[*n], 96, "%s", s);
    (*n)++;
}

/* Zeigt die aufgezeichnete Bewertungs-Ausgabe und extrahiert Fehlergründe.
 * reason: bevorzugt die "[REASON] <token>"-Zeilen aus testlib.h (stabile,
 * aggregierbare Tokens; max. 3, deduppliziert, ' ; ' getrennt); Fallback:
 * volle "[FAIL] <name>: ..." -Zeilen (nur wenn überhaupt keine [REASON]-
 * Zeilen existieren – z. B. Harnesses, die ausschließlich tl_fail nutzen).
 * Max. rn-1 Zeichen. Rückgabe: 1 wenn eine TIMEOUT-Zeile vorkam, sonst 0. */
static int show_grade_output(const char *path, char *reason, size_t rn)
{
    reason[0] = '\0';
    int timeout_seen = 0;
    FILE *f = fopen(path, "r");
    if (f == NULL)
        return 0;
    char line[1024];
    static char reasons[3][96];
    int nr = 0;
    static char fails[3][96];
    int nf = 0;
    while (fgets(line, sizeof(line), f) != NULL)
    {
        fputs(line, stdout);
        if (strncmp(line, "[REASON]", 8) == 0)
        {
            const char *p = line + 9;
            while (*p == ' ' || *p == '\t')
                p++;
            char tok[96];
            snprintf(tok, sizeof(tok), "%s", p);
            size_t tl = strlen(tok);
            while (tl > 0 && (tok[tl - 1] == '\n' || tok[tl - 1] == '\r'))
                tok[--tl] = '\0';
            add_unique(reasons, &nr, tok);
        }
        else if (strncmp(line, "[FAIL]", 6) == 0)
        {
            /* Volle Zeile als Fallback-Grund (wird nur verwertet, wenn
             * keine [REASON]-Zeilen existieren) */
            const char *p = line + 6;
            while (*p == ' ' || *p == '\t')
                p++;
            char tok[96];
            snprintf(tok, sizeof(tok), "%s", p);
            size_t tl = strlen(tok);
            while (tl > 0 && (tok[tl - 1] == '\n' || tok[tl - 1] == '\r'))
                tok[--tl] = '\0';
            add_unique(fails, &nf, tok);
        }
        else if (strncmp(line, "TIMEOUT:", 8) == 0)
            timeout_seen = 1;
    }
    fclose(f);
    fflush(stdout);
    const char *src[3];
    int ns = 0;
    if (nr > 0)
    {
        for (int i = 0; i < nr; i++)
            src[ns++] = reasons[i];
    }
    else if (nf > 0)
    {
        for (int i = 0; i < nf; i++)
            src[ns++] = fails[i];
    }
    size_t used = 0;
    for (int i = 0; i < ns && rn > 1; i++)
    {
        int w;
        if (i == 0)
            w = snprintf(reason + used, rn - used, "%s", src[i]);
        else
            w = snprintf(reason + used, rn - used, " ; %s", src[i]);
        if (w < 0 || (size_t)w >= rn - used)
            break; /* Puffer voll – weiteren Grund anhängen sinnlos */
        used += (size_t)w;
    }
    return timeout_seen;
}

/* Extrahiert die erste Zeile, die wie eine Funktions-Prototyp-Deklaration
 * aussieht (beginnt mit Bezeichner oder Stern, enthält '(', endet auf
 * ");"), aus dem Aufgabentext – Grundlage für den Auto-Prefill der
 * Kandidaten-Datei. */
static void extract_prototype(const char *assignment_path, char *out, size_t n)
{
    out[0] = '\0';
    FILE *f = fopen(assignment_path, "r");
    if (f == NULL)
        return;
    char line[1024];
    while (fgets(line, sizeof(line), f) != NULL)
    {
        size_t l = strlen(line);
        while (l > 0 && (line[l - 1] == '\n' || line[l - 1] == '\r' ||
                         line[l - 1] == ' ' || line[l - 1] == '\t'))
            line[--l] = '\0';
        size_t s = 0;
        while (line[s] == ' ' || line[s] == '\t')
            s++;
        const char *t = line + s;
        if (t[0] == '\0' || t[0] == '-' || t[0] == '#' || t[0] == '/')
            continue;
        if (strchr(t, '(') == NULL)
            continue;
        size_t len = strlen(t);
        if (len < 3 || strcmp(t + len - 2, ");") != 0)
            continue;
        if (!(isalpha((unsigned char)t[0]) || t[0] == '_' || t[0] == '*'))
            continue;
        snprintf(out, n, "%s", t);
        break;
    }
    fclose(f);
}

/* Baut die Kandidaten-Datei(en) im Workspace auf, falls nicht vorhanden.
 * proto != NULL && proto[0] != '\0': die erste neu angelegte Datei bekommt
 * die Prototyp-Zeile als Zeile 1 (Auto-Prefill, nur Funktionstyp). */
static void ensure_candidate_files(const char *ws, const char *cand_file,
                                   const char *proto)
{
    FILE *f = fopen(cand_file, "r");
    if (f == NULL)
        return;
    char entry[256];
    int prefilled = 0;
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
            {
                if (!prefilled && proto != NULL && proto[0] != '\0')
                {
                    fprintf(nf, "%s\n", proto);
                    prefilled = 1;
                }
                fclose(nf);
            }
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
 * die zentrale Ablage g_work_root (Kandidaten-Code), der Legacy-Pfad
 * <state_dir>/work sowie state/exam.state und state/result_*.txt. */
static void wipe_old_attempt(const char *state_dir)
{
    char path[4096];
    if (g_work_root != NULL && g_work_root[0] != '\0')
    {
        snprintf(path, sizeof(path), "%s", g_work_root);
        rm_rf(path);
    }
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
                char full[4096], hist[4096], dest[4096];
                snprintf(full, sizeof(full), "%s/%s", state_dir, ent->d_name);
                /* Archivieren statt löschen (#11): state/history/ ist die
                 * permanente Ergebnis-Historie (überlebt auch reset_state). */
                snprintf(hist, sizeof(hist), "%s/history", state_dir);
                mkdir_p(hist);
                snprintf(dest, sizeof(dest), "%s/%s", hist, ent->d_name);
                if (rename(full, dest) != 0)
                {
                    /* rename über Dateisysteme hinweg: kopieren + löschen */
                    FILE *src = fopen(full, "rb");
                    FILE *dst = fopen(dest, "wb");
                    if (src != NULL && dst != NULL)
                    {
                        static char bufs[8192];
                        size_t nb;
                        while ((nb = fread(bufs, 1, sizeof(bufs), src)) > 0)
                        {
                            size_t wn = fwrite(bufs, 1, nb, dst);
                            (void)wn;
                        }
                    }
                    if (src != NULL)
                        fclose(src);
                    if (dst != NULL)
                        fclose(dst);
                    remove(full);
                }
                nres++;
            }
        }
        closedir(d);
    }
    printf(TR("Alter Prüfungsstand gelöscht (neuer Durchgang): %s, "
              "state/exam.state, %d Result-Datei(en) → state/history/.\n",
              "Old exam state wiped (new attempt): %s, "
              "state/exam.state, %d result file(s) → state/history/.\n"),
           (g_work_root != NULL && g_work_root[0] != '\0') ? g_work_root : "-",
           nres);
}

/* ---- UX-Helfer: fester Schreibordner, Farbe, Abbruch ------------------------ */

/* Farb-Helfer für die Bewertungszeile: grün/rot nur bei echtem TTY
 * und wenn NO_COLOR nicht gesetzt ist. */
static const char *vcol(int ok)
{
    return g_color ? (ok ? "\033[32m" : "\033[31m") : "";
}

static const char *vreset(void)
{
    return g_color ? "\033[0m" : "";
}

/* Timer-Färbung nach Restzeit-Anteil: grün >= 50 %, gelb >= 20 %,
 * rot+fett < 20 %; wirkt nur bei g_color. Statischer Puffer (einthrading). */
static const char *time_col(const char *s, long rem)
{
    if (g_color == 0)
        return s;
    double frac = (g_limit > 0) ? (double)rem / (double)g_limit : 1.0;
    const char *col = (frac >= 0.5) ? "\033[32m"
                    : ((frac >= 0.2) ? "\033[33m" : "\033[1;31m");
    static char buf[160];
    snprintf(buf, sizeof(buf), "%s%s\033[0m", col, s);
    return buf;
}

/* Fortschritts-Punkte für den Level-Prompt ("●●○○"): als String-Puffer
 * gebaut – Multi-Byte-UTF8-Zellen dürfen nicht in char-Arrays schreiben. */
static void progress_dots(char *buf, size_t n, int done, int total)
{
    size_t k = 0;
    if (n == 0)
        return;
    buf[0] = '\0';
    for (int j = 0; j < total; j++)
    {
        const char *ch = (j < done) ? "●" : "○";
        if (k + 8 >= n)
            break;
        int w = snprintf(buf + k, n - k, "%s", ch);
        if (w < 0)
            break;
        k += (size_t)w;
    }
}

/* Leert den Screen (wirkt nur wenn g_clear; ab Level 2 aufgerufen). */
static void clear_screen(void)
{
    if (g_clear)
    {
        printf("\033[2J\033[H");
        fflush(stdout);
    }
}

/* Sicherheitsabfrage bei 'q': 1 = abbrechen, 0 = weiter.
 * Bei EOF (Ctrl-D) wird abgebrochen. */
static int confirm_abort(void)
{
    printf(TR("\n  Wirklich abbrechen? Alle verbleibenden Fragen = 0 Punkte. [j/N]: ",
              "\n  Really abort? All remaining questions = 0 points. [y/N]: "));
    fflush(stdout);
    char a[64];
    if (fgets(a, sizeof(a), stdin) == NULL)
        return 1;
    size_t l = strlen(a);
    while (l > 0 && (a[l - 1] == '\n' || a[l - 1] == '\r' || a[l - 1] == ' '))
        a[--l] = '\0';
    return (a[0] == 'j' || a[0] == 'J' || a[0] == 'y' || a[0] == 'Y') ? 1 : 0;
}

/* Bewertet einen Kandidaten.
 * type == "function": harness.c + workspace-SOURCEN together kompiliert.
 * type == "program":  workspace-SOURCEN -> Kandidaten-Binary; harness.c
 *                     separat, Harness bekommt Pfad zum Binary als argv[1].
 * Rückgabe: 1 = bestanden (alle Tests), 0 = nicht bestanden, 2 = Timeout.
 * reason: Fehlergrund (max rn-1 Zeichen; bei Fehlschlag gefüllt – für das
 * Ereignis-Log der Fehler-Analyse). */
static int grade(const char *ex_dir, const char *type, const char *ws,
                 const char *cflags, char *reason, size_t rn)
{
    char cmd[8192];
    char harness[4096], test_bin[4096], build[4096], gout[4096];
    snprintf(harness, sizeof(harness), "%s/harness.c", ex_dir);
    /* Build-Artefakte (test_bin, Kandidaten-Binary, Bewertungs-Ausgabe)
     * landen versteckt in <ws>/.build, damit der Workspace nur
     * Kandidaten-Quellen zeigt. */
    snprintf(build, sizeof(build), "%s/.build", ws);
    mkdir_p(build);
    snprintf(test_bin, sizeof(test_bin), "%s/.build/test_bin", ws);
    snprintf(gout, sizeof(gout), "%s/.build/grade_out.txt", ws);

    int rc;
    if (strcmp(type, "program") == 0)
    {
        /* 1) Harness allein kompilieren – muss ohne Kandidaten linken */
        snprintf(cmd, sizeof(cmd),
                 "gcc %s -I\"%s/tester\" -o \"%s\" \"%s\" > \"%s\" 2>&1",
                 cflags, g_root, test_bin, harness, gout);
        printf(TR("\n>>> Kompiliere Harness ...\n",
                  "\n>>> Compiling harness ...\n"));
        if (run_shell(cmd) != 0)
        {
            show_grade_output(gout, reason, rn);
            printf(TR(">>> Harness-Kompilierung fehlgeschlagen.\n",
                      ">>> Harness compilation failed.\n"));
            snprintf(reason, rn, "harness-compile-error");
            return 0;
        }
        /* 2) Kandidaten-Programm kompilieren (alle *.c im Workspace) */
        char cand[4096];
        snprintf(cand, sizeof(cand), "%s/.build/candidate", ws);
        snprintf(cmd, sizeof(cmd),
                 "gcc %s -o \"%s\" \"%s\"/*.c > \"%s\" 2>&1", cflags, cand, ws, gout);
        printf(TR("\n>>> Kompiliere Kandidaten ...\n",
                  "\n>>> Compiling candidate ...\n"));
        if (run_shell(cmd) != 0)
        {
            show_grade_output(gout, reason, rn);
            printf(TR(">>> Kompilierung fehlgeschlagen – 0 Punkte.\n",
                      ">>> Compilation failed – 0 points.\n"));
            snprintf(reason, rn, "compile-error");
            return 0;
        }
        /* 3) Tests fahren (mit Timeout gegen Endlosschleifen) */
        snprintf(cmd, sizeof(cmd), "timeout %ld \"%s\" \"%s\" > \"%s\" 2>&1",
                 g_grade_timeout, test_bin, cand, gout);
        rc = run_shell(cmd);
    }
    else /* function */
    {
        /* Harness + Kandidaten Together kompilieren und Link prüfen */
        snprintf(cmd, sizeof(cmd),
                 "gcc %s -I\"%s/tester\" -o \"%s\" \"%s\" \"%s\"/*.c > \"%s\" 2>&1",
                 cflags, g_root, test_bin, harness, ws, gout);
        printf(TR("\n>>> Kompiliere Kandidat + Harness ...\n",
                  "\n>>> Compiling candidate + harness ...\n"));
        if (run_shell(cmd) != 0)
        {
            show_grade_output(gout, reason, rn);
            printf(TR(">>> Kompilierung fehlgeschlagen – 0 Punkte.\n",
                      ">>> Compilation failed – 0 points.\n"));
            snprintf(reason, rn, "compile-error");
            return 0;
        }
        snprintf(cmd, sizeof(cmd), "timeout %ld \"%s\" > \"%s\" 2>&1",
                 g_grade_timeout, test_bin, gout);
        rc = run_shell(cmd);
    }
    int timeout_seen = show_grade_output(gout, reason, rn);
    if (timeout_seen || rc == 124)
    {
        if (reason[0] == '\0')
            snprintf(reason, rn, "timeout");
        if (rc == 124)
            printf(TR("\n>>> Bewertung-Timeout nach %ld Sekunden – 0 Punkte.\n",
                      "\n>>> Grading timeout after %ld seconds – 0 points.\n"),
                   g_grade_timeout);
        return 2;
    }
    if (reason[0] == '\0' && rc != 0)
        snprintf(reason, rn, "test-failed (exit %d)", rc);
    return (rc == 0) ? 1 : 0;
}
static void banner(void)
{
    printf("\n");
    printf("============================================================\n");
    printf("   RANK 02 – C EXAM  %s\n",
           TR("(Prüfungsumgebung)", "(exam environment)"));
    printf("============================================================\n");
    printf("  %s\n", TR("Regeln:", "Rules:"));
    printf("   - %s\n", TR("4 Level, pro Level genau 1 Frage (zufällig aus dem Pool)",
                           "4 levels, exactly 1 question per level (random from the pool)"));
    printf("   - %s\n", TR("Unendlich viele Versuche pro Level – erst bei RICHTIG weiter",
                           "Unlimited attempts per level – advance only on CORRECT"));
    if (g_limit >= 3600 && g_limit % 3600 == 0)
        printf(TR("   - Gesamttimer: %ld Stunden für alle 4 Fragen\n",
                  "   - Overall timer: %ld hours for all 4 questions\n"),
               g_limit / 3600);
    else
        printf(TR("   - Gesamttimer: %ld Sekunden für alle 4 Fragen\n",
                  "   - Overall timer: %ld seconds for all 4 questions\n"), g_limit);
    printf(TR("   - %d Punkte pro Frage, %d gesamt – keine Teillösungen\n",
              "   - %d points per question, %d total – no partial solutions\n"),
           POINTS_PER_QUESTION, POINTS_PER_QUESTION * NUM_LEVELS);
    printf("============================================================\n\n");
}

int main(int argc, char **argv)
{
    if (argc < 2)
    {
        fprintf(stderr, TR("Benutzung: %s <root-dir>\n",
                           "Usage: %s <root-dir>\n"), argv[0]);
        return 2;
    }
    g_root = argv[1];
    init_analytics();
    /* Ablage für Kandidaten-Code: EXAM_WORK_ROOT (von start.sh auf
     * <repo>/WORK/<exam> gesetzt); Fallback ohne Env: <root>/state/work. */
    {
        const char *wr = getenv("EXAM_WORK_ROOT");
        if (wr != NULL && wr[0] != '\0')
            g_work_root = wr;
        else
        {
            static char fb[4096];
            snprintf(fb, sizeof(fb), "%s/state/work", g_root);
            g_work_root = fb;
        }
    }
    g_start_wall = time(NULL);
    g_start_mono = mono_now();

    const char *env_lang = getenv("EXAM_LANG");
    /* Strict: nur "de"/"en" (case-insensitive) werden akzeptiert; alles
     * andere ist ein Fehler -> Warnung + Default EN. */
    char lang_buf[64];
    lang_buf[0] = '\0';
    size_t li = 0;
    if (env_lang != NULL)
    {
        for (; env_lang[li] != '\0' && li + 1 < sizeof(lang_buf); li++)
        {
            char c = env_lang[li];
            lang_buf[li] = (c >= 'A' && c <= 'Z') ? (char)(c + 32) : c;
        }
        lang_buf[li] = '\0';
    }
    const char *lang;
    if (lang_buf[0] == '\0')
        lang = "en"; /* Default: Englisch */
    else if (strcmp(lang_buf, "de") == 0)
        lang = "de";
    else if (strcmp(lang_buf, "en") == 0)
        lang = "en";
    else
    {
        fprintf(stderr,
                "EXAM_LANG='%s' ungültig (erwartet: de|en) – Default EN.\n"
                "EXAM_LANG='%s' invalid (expected: de|en) – default EN.\n",
                env_lang, env_lang);
        lang = "en";
    }
    g_lang_en = (strcmp(lang, "en") == 0);
    g_color = isatty(STDOUT_FILENO) && getenv("NO_COLOR") == NULL;
    {
        const char *ec = getenv("EXAM_CLEAR_SCREEN");
        g_clear = isatty(STDOUT_FILENO) && !(ec != NULL && ec[0] == '0');
    }
    const char *env_time = getenv("EXAM_TIME");
    if (env_time != NULL && env_time[0] != '\0')
        g_limit = strtol(env_time, NULL, 10);
    const char *env_gt = getenv("EXAM_GRADE_TIMEOUT");
    if (env_gt != NULL && env_gt[0] != '\0')
    {
        long t = strtol(env_gt, NULL, 10);
        if (t > 0)
            g_grade_timeout = t;
    }
    const char *env_cflags = getenv("EXAM_CFLAGS");
    const char *cflags = (env_cflags != NULL && env_cflags[0] != '\0')
                         ? env_cflags : DEFAULT_CFLAGS;

    signal(SIGALRM, on_alarm);
    signal(SIGINT, on_sigint);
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
    int abort_exam = 0;   /* Nutzer hat abgebrochen (q / EOF / Ctrl+C) */
    int timeout_hit = 0;  /* Gesamtes Zeitlimit erreicht */
    int warned_25 = 0;    /* 25-%-Restzeit-Warnung bereits ausgegeben */
    int warned_10 = 0;    /* 10-%-Restzeit-Warnung bereits ausgegeben */
    for (int level = 1; level <= NUM_LEVELS; level++)
    {
        if (g_time_up || time_left() <= 0)
        {
            printf(TR("\n⏰ Zeit abgelaufen – verbleibende Fragen: 0 Punkte.\n",
                     "\n⏰ Time's up – remaining questions: 0 points.\n"));
            break;
        }
        char left[32];
        fmt_left(left, sizeof(left));
        if (level > 1)
            clear_screen();

        char level_dir[4096];
        snprintf(level_dir, sizeof(level_dir), "%s/subjects/level%d", g_root, level);
        static char names[NUM_LEVELS][64][256];
        int n = list_subdirs(level_dir, names[level - 1], 64);
        if (n == 0)
        {
            printf(TR("Keine Subjects in %s – Level %d übersprungen.\n",
                      "No subjects in %s – level %d skipped.\n"), level_dir, level);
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
                printf(TR("Achtung: %s='%s' nicht gefunden – Zufall.\n",
                          "Warning: %s='%s' not found – using random.\n"),
                       force_var, force);
        }
        if (chosen == NULL)
        {
            /* Gewichtete Auswahl: Basis-Gewicht (Datei "weight", Ganzzahl
             * >= 1, Default 1) × Streak-Faktor – wer ein Subject 10× in
             * Folge ohne Fehler richtig hatte, bekommt es ~10× seltener
             * gestellt (MATURE_FACTOR). */
            double total = 0.0;
            double eff[64];
            for (int i = 0; i < n; i++)
            {
                char wp[4096];
                snprintf(wp, sizeof(wp), "%s/%s/weight", level_dir,
                         names[level - 1][i]);
                int streak = streak_of(names[level - 1][i]);
                eff[i] = (double)read_weight(wp) *
                         ((streak >= MATURE_STREAK) ? MATURE_FACTOR : 1.0);
                total += eff[i];
            }
            double r = ((double)rand() / (double)RAND_MAX) * total;
            double acc = 0.0;
            for (int i = 0; i < n; i++)
            {
                acc += eff[i];
                if (r < acc)
                {
                    chosen = names[level - 1][i];
                    break;
                }
            }
            if (chosen == NULL)
                chosen = names[level - 1][n - 1];
        }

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
        {
            int streak = streak_of(chosen);
            printf(TR("  LEVEL %d/4 – Aufgabe: %s%s\n",
                      "  LEVEL %d/4 – Question: %s%s\n"),
                   level, chosen, (streak >= 2) ? " 🔥" : "");
        }
        printf("============================================================\n\n");
        print_assignment(lang, ex_dir);

        char ws[4096];
        snprintf(ws, sizeof(ws), "%s/level%d/%s", g_work_root, level, chosen);
        mkdir_p(ws);
        /* Auto-Prefill: bei Funktionstyp den Prototyp aus dem Aufgabentext
         * in die erste Kandidaten-Datei schreiben (Programm: nicht). */
        char proto[1024] = "";
        if (strcmp(type, "function") == 0)
        {
            char apath[4096];
            snprintf(apath, sizeof(apath), "%s/assignment_%s.txt", ex_dir, lang);
            extract_prototype(apath, proto, sizeof(proto));
            if (proto[0] == '\0')
            {
                snprintf(apath, sizeof(apath), "%s/assignment_en.txt", ex_dir);
                extract_prototype(apath, proto, sizeof(proto));
            }
        }
        ensure_candidate_files(ws, cand_file, proto);

        printf("\n------------------------------------------------------------\n");
        printf(TR("  📁 Schreibordner : %s   (Level %d/%d: %s)\n",
                  "  📁 Your folder   : %s   (Level %d/%d: %s)\n"),
               g_work_root, level, NUM_LEVELS, chosen);
        printf(TR("     Datei(en)     : %s   ·   Typ: %s\n",
                  "     File(s)       : %s   ·   Type: %s\n"), chosen, type);
        if (proto[0] != '\0')
            printf(TR("     Prototyp      : %s (vorbefüllt)\n",
                      "     Prototype     : %s (prefilled)\n"), proto);
        printf(TR("     Code schreiben, dann ENTER = bewerten.  'q'+ENTER = Abbruch.\n",
                  "     Write code, then ENTER = grade.  'q'+ENTER = quit.\n"));
        printf("------------------------------------------------------------\n");

        char input[256];
        abort_exam = 0;
        timeout_hit = 0;
        int passed = 0;
        int attempts = 0;
        for (;;)
        {
            if (g_sigint)
            {
                g_sigint = 0;
                if (confirm_abort())
                {
                    abort_exam = 1;
                    break;
                }
                continue;
            }
            if (g_time_up || time_left() <= 0)
            {
                printf(TR("\n⏰ Zeit abgelaufen – verbleibende Fragen: 0 Punkte.\n",
                         "\n⏰ Time's up – remaining questions: 0 points.\n"));
                timeout_hit = 1;
                break;
            }
            /* Timer-Warnung bei 25 % / 10 % Restzeit (je einmal, mit Bell) */
            {
                long rem = time_left();
                if (warned_25 == 0 && rem > 0 && rem * 4 <= g_limit)
                {
                    warned_25 = 1;
                    printf("\a%s\n", TR("⚠️  Nur noch ~25 % Zeit – pace dich!",
                                         "⚠️  Only ~25% of the time left – pick up the pace!"));
                    fflush(stdout);
                }
                if (warned_10 == 0 && rem > 0 && rem * 10 <= g_limit)
                {
                    warned_10 = 1;
                    printf("\a%s\n", TR("⚠️  Nur noch ~10 % Zeit – Finale!",
                                         "⚠️  Only ~10% of the time left – final sprint!"));
                    fflush(stdout);
                }
            }
            fmt_left(left, sizeof(left));
            {
                char dots[NUM_LEVELS * 4 + 1];
                progress_dots(dots, sizeof(dots), level - 1, NUM_LEVELS);
                printf("[L%d/%d ⏱%s %s %d/%d] >>> ", level, NUM_LEVELS,
                       time_col(left, time_left()), dots,
                       g_score, POINTS_PER_QUESTION * NUM_LEVELS);
            }
            fflush(stdout);
            if (fgets(input, sizeof(input), stdin) == NULL)
            {
                if (errno == EINTR)
                {
                    /* Ctrl+C: Rückfrage statt sofortigem Abbruch */
                    g_sigint = 0;
                    if (confirm_abort())
                    {
                        abort_exam = 1;
                        break;
                    }
                    continue;
                }
                abort_exam = 1;
                break;
            }
            {
                size_t l = strlen(input);
                while (l > 0 && (input[l - 1] == '\n' || input[l - 1] == '\r' || input[l - 1] == ' '))
                    input[--l] = '\0';
                if (strcmp(input, "q") == 0 || strcmp(input, "Q") == 0)
                {
                    if (confirm_abort())
                    {
                        abort_exam = 1;
                        break;
                    }
                    continue;
                }
            }
            {
                char reason[512] = "";
                char level_str[32];
                int gres;
                gres = grade(ex_dir, type, ws, cflags, reason, sizeof(reason));
                passed = (gres == 1);
                attempts++;
                snprintf(level_str, sizeof(level_str), "level%d", level);
                record_event(chosen, level_str,
                             (gres == 1) ? "PASS" : ((gres == 2) ? "TIMEOUT" : "FAIL"),
                             reason);
            }
            if (passed)
            {
                g_score += POINTS_PER_QUESTION;
                g_levels_done++;
                snprintf(level_results[level - 1], 256, "%s: %d/%d %s",
                         chosen, POINTS_PER_QUESTION, POINTS_PER_QUESTION,
                         TR("Punkte", "points"));
            }
            write_state(chosen);

            fmt_left(left, sizeof(left));
            printf("\n>>> %s: %s%s%s  |  %s: %d  |  %s: %d/%d  |  %s: %s\n",
                   TR("Bewertung", "Grading"),
                   vcol(passed),
                   passed ? TR("RICHTIG ✓", "CORRECT ✓") : TR("FALSCH ✗", "WRONG ✗"),
                   vreset(),
                   TR("Versuch", "Attempt"), attempts,
                   TR("Gesamt", "Total"), g_score, POINTS_PER_QUESTION * NUM_LEVELS,
                   TR("Zeit übrig", "Time left"), left);
            if (passed)
                break;
            printf(TR(">>> FALSCH – Code überarbeiten und ENTER für den nächsten\n"
                      "    Versuch drücken (unendlich viele Versuche pro Level).\n",
                      ">>> WRONG – revise your code and press ENTER for the next\n"
                      "    attempt (unlimited attempts per level).\n"));
        }
        if (abort_exam)
        {
            printf(TR("\nPrüfung abgebrochen. Verbleibende Fragen: 0 Punkte.\n",
                     "\nExam aborted. Remaining questions: 0 points.\n"));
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
        fprintf(rf, TR("Rank 02 C Exam – Ergebnis %s\n",
                       "Rank 02 C Exam – Result %s\n"), stamp);
        for (int i = 0; i < NUM_LEVELS; i++)
            fprintf(rf, "  Level %d: %s\n", i + 1, level_results[i]);
        fprintf(rf, TR("  GESAMT: %d/%d Punkte\n", "  TOTAL: %d/%d points\n"),
                g_score, POINTS_PER_QUESTION * NUM_LEVELS);
        fclose(rf);
    }

    printf("\n============================================================\n");
    printf("  %s\n", TR("PRÜFUNG BEENDET", "EXAM FINISHED"));
    for (int i = 0; i < NUM_LEVELS; i++)
        printf("   Level %d: %s\n", i + 1, level_results[i]);
    printf(TR("  GESAMT: %d/%d Punkte\n", "  TOTAL: %d/%d points\n"),
           g_score, POINTS_PER_QUESTION * NUM_LEVELS);
    {
        long elapsed = (long)(time(NULL) - g_start_wall);
        if (elapsed < 0)
            elapsed = 0;
        printf(TR("  Dauer: %02ld:%02ld:%02ld\n", "  Duration: %02ld:%02ld:%02ld\n"),
               elapsed / 3600, (elapsed % 3600) / 60, elapsed % 60);
    }
    printf(TR("  Ergebnis gespeichert in: %s\n", "  Result saved to: %s\n"),
           result_path);
    {
        /* Repo-Wurzel ermitteln: <repo>/Data/c_exam → <repo> */
        char repo[4096];
        snprintf(repo, sizeof(repo), "%s", g_root);
        char *c1 = strrchr(repo, '/');
        if (c1 != NULL)
            *c1 = '\0';
        char *c2 = strrchr(repo, '/');
        if (c2 != NULL)
            *c2 = '\0';
        printf("  📊 Reports: %s/state/reports/c_exam_errors.md · %s/state/analytics/c_events.md\n",
               repo, repo);
    }
    if (abort_exam || timeout_hit)
        printf("\a");
    printf("============================================================\n");
    write_state(TR("BEENDET", "FINISHED"));
    {
        /* Grund des Exam-Endes: Abbruch / Zeitlimit / regulär */
        const char *end_cause = (abort_exam) ? "🛑 aborted;"
                              : (timeout_hit) ? "⏰ time limit reached;"
                                              : "";
        char end_reason[288];
        snprintf(end_reason, sizeof(end_reason), "%sscore=%d/%d;done=%d/%d",
                 end_cause, g_score, POINTS_PER_QUESTION * NUM_LEVELS,
                 g_levels_done, NUM_LEVELS);
        record_event("_exam_end", "-", "EXAM_END", end_reason);
    }
    compact_log();
    return 0;
}