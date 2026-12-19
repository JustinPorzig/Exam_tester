/* =========================================================================
 * testlib.h – gemeinsame Test-Helfer für alle Exam-Harnesses.
 *
 * Jedes subjects/levelX/<uebung>/harness.c bindet diese Datei ein und
 * beendet sich mit:  return tl_summary();
 *
 * Konventionen:
 *   [OK]     <testname>      – Test bestanden
 *   [FAIL]   <testname>: ... – Test fehlgeschlagen (menschlich, einzeilig)
 *   [REASON] <token>         – maschinenlesbarer Fehlergrund fürs
 *                              Ereignis-Log (stabiles Vokabular, siehe
 *                              tl_diff_kind; gleiche Tokens wie testlib.py)
 * Der Harness-Exitcode ist 0 nur wenn ALLE Tests bestanden
 * (keine Teillösungen – alles oder nichts, 25 Punkte).
 * ========================================================================= */
#ifndef TESTLIB_H
#define TESTLIB_H

#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <signal.h>

#define TL_UNUSED __attribute__((unused))

static int tl_failures = 0;
static int tl_passed = 0;

/* UI-Sprache der Harness-Meldungen: EXAM_LANG=en (case-insensitive, alles was
 * mit 'e' beginnt) → Englisch; sonst Deutsch. Gleiche Regel wie tester/exam.c. */
static int TL_UNUSED tl_lang_en(void)
{
    const char *l = getenv("EXAM_LANG");
    if (l == NULL)
        return 0;
    while (*l == ' ' || *l == '\t')
        l++;
    return (*l == 'e' || *l == 'E');
}

static void TL_UNUSED tl_alarm_handler(int sig)
{
    (void)sig;
    static const char msg_de[] = "TIMEOUT: Testlauf abgebrochen (120sueberschreitung).\n";
    static const char msg_en[] = "TIMEOUT: test run aborted (120 s exceeded).\n";
    const char *msg = tl_lang_en() ? msg_en : msg_de;
    ssize_t r = write(STDOUT_FILENO, msg, strlen(msg));
    (void)r;
    _exit(1);
}

__attribute__((constructor))
static void TL_UNUSED tl_init(void)
{
    signal(SIGALRM, tl_alarm_handler);
    alarm(120);
}

/* Escaped Steuerzeichen (< 0x20, 0x7F) in eine einzeilige Darstellung um:
 * \n, \r, \t als Escape, alles andere als \xNN. So sprengt Kandidaten-
 * Ausgabe in Harness-Meldungen nie mehrere Zeilen und der Prüfungs-
 * controller kann zeilenweise parsen. Kürzt nach n-1 Zeichen (die volle
 * Länge steht weiterhin im Byte-Zähler der Meldung). */
static void TL_UNUSED tl_esc(char *dst, size_t n, const char *src)
{
    size_t j = 0;
    if (n == 0)
        return;
    if (src == NULL)
        src = "(null)";
    for (; *src != '\0'; src++)
    {
        unsigned char c = (unsigned char)*src;
        const char *rep = NULL;
        char hex[8];
        if (c == '\n')
            rep = "\\n";
        else if (c == '\r')
            rep = "\\r";
        else if (c == '\t')
            rep = "\\t";
        else if (c < 0x20 || c == 0x7F)
        {
            snprintf(hex, sizeof(hex), "\\x%02X", c);
            rep = hex;
        }
        if (rep != NULL)
        {
            while (*rep != '\0')
            {
                if (j + 1 >= n)
                {
                    dst[j] = '\0';
                    return;
                }
                dst[j++] = *rep++;
            }
        }
        else
        {
            if (j + 1 >= n)
                break;
            dst[j++] = (char)c;
        }
    }
    dst[j] = '\0';
}

/* Klassifiziert den Unterschied zwischen got und expected als stabiles,
 * maschinenlesbares Token (als "[REASON] <token>"-Zeile ausgegeben →
 * landet im Ereignis-Log → tools/error_report.py aggregiert): crash,
 * trailing-whitespace-only, missing-tail, extra-output, value-mismatch.
 * Gleiches Vokabular in tester/testlib.py (Python-Harnesses). */
static const char *TL_UNUSED tl_diff_kind(const char *got, const char *expected)
{
    if (got == NULL || expected == NULL)
        return "crash";
    size_t gl = strlen(got);
    size_t el = strlen(expected);
    while (gl > 0 && (got[gl - 1] == '\n' || got[gl - 1] == '\r' ||
                      got[gl - 1] == ' ' || got[gl - 1] == '\t'))
        gl--;
    while (el > 0 && (expected[el - 1] == '\n' || expected[el - 1] == '\r' ||
                      expected[el - 1] == ' ' || expected[el - 1] == '\t'))
        el--;
    if (gl == el && memcmp(got, expected, gl) == 0)
        return "trailing-whitespace-only";
    if (gl < el && memcmp(got, expected, gl) == 0)
        return "missing-tail";
    if (el < gl && memcmp(expected, got, el) == 0)
        return "extra-output";
    return "value-mismatch";
}

static void TL_UNUSED tl_ok(const char *name)
{
    printf("[OK]   %s\n", name);
    tl_passed++;
}

static void TL_UNUSED tl_fail(const char *name, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    printf("[FAIL] %s: ", name);
    vprintf(fmt, ap);
    printf("\n");
    va_end(ap);
    tl_failures++;
}

static void TL_UNUSED tl_check_int(const char *name, long long got, long long expected)
{
    if (got == expected)
        tl_ok(name);
    else
    {
        if (tl_lang_en())
            printf("[FAIL] %s: expected %lld, got %lld\n", name, expected, got);
        else
            printf("[FAIL] %s: erwartet %lld, erhalten %lld\n", name, expected, got);
        printf("[REASON] value-mismatch\n");
        tl_failures++;
    }
}

static void TL_UNUSED tl_check_str(const char *name, const char *got, const char *expected)
{
    if (got != NULL && strcmp(got, expected) == 0)
        tl_ok(name);
    else
    {
        char esc_g[512], esc_e[512];
        tl_esc(esc_g, sizeof(esc_g), got);
        tl_esc(esc_e, sizeof(esc_e), expected);
        if (tl_lang_en())
            printf("[FAIL] %s: expected <<%s>>, got <<%s>>\n",
                   name, esc_e, esc_g);
        else
            printf("[FAIL] %s: erwartet <<%s>>, erhalten <<%s>>\n",
                   name, esc_e, esc_g);
        printf("[REASON] %s\n", tl_diff_kind(got, expected));
        tl_failures++;
    }
}

static void TL_UNUSED tl_check_mem(const char *name, const void *got,
                                   const void *expected, size_t n)
{
    if (got != NULL && memcmp(got, expected, n) == 0)
        tl_ok(name);
    else
    {
        if (tl_lang_en())
            printf("[FAIL] %s: memory mismatch (%zu bytes)\n", name, n);
        else
            printf("[FAIL] %s: Speicher ungleich (%zu Bytes)\n", name, n);
        printf("[REASON] memory-mismatch\n");
        tl_failures++;
    }
}

/* Liest alle Bytes aus einem pipe-FD (Parent-Seite). */
static TL_UNUSED char *tl_read_all(int fd, size_t *out_len)
{
    char *out = NULL;
    size_t cap = 0, len = 0;
    char buf[4096];
    ssize_t n;
    while ((n = read(fd, buf, sizeof(buf))) > 0)
    {
        if (len + (size_t)n + 1 > cap)
        {
            cap = (cap == 0) ? 8192 : cap;
            while (cap < len + (size_t)n + 1)
                cap *= 2;
            char *tmp = realloc(out, cap);
            if (tmp == NULL)
                break;
            out = tmp;
        }
        memcpy(out + len, buf, (size_t)n);
        len += (size_t)n;
    }
    if (out_len != NULL)
        *out_len = len;
    if (out == NULL)
    {
        out = calloc(1, 1);
        if (out == NULL)
            return NULL;
    }
    out[len] = '\0'; /* NUL-Terminiert fuer tl_check_str/strcmp */
    return out;
}

/* Fork+exec eines Kandidaten-Programms; stdout wird exakt (Byte-fuer-Byte)
 * mit expected verglichen. expected == NULL bedeutet: nur Absturz frei.
 * Per-Lauf-Timeout 10s (Alarm ueberlebt execve im Kind). */
static void TL_UNUSED tl_run_prog(const char *name, const char *prog,
                                  char *const av[], const char *expected)
{
    int pfd[2];
    if (pipe(pfd) < 0)
    {
        perror("pipe");
        tl_failures++;
        return;
    }
    pid_t pid = fork();
    if (pid < 0)
    {
        perror("fork");
        close(pfd[0]);
        close(pfd[1]);
        tl_failures++;
        return;
    }
    if (pid == 0)
    {
        alarm(10); /* Kind-Timeout */
        close(pfd[0]);
        if (dup2(pfd[1], STDOUT_FILENO) < 0)
            _exit(127);
        close(pfd[1]);
        execv(prog, av);
        _exit(127);
    }
    close(pfd[1]);
    size_t len = 0;
    char *out = tl_read_all(pfd[0], &len);
    close(pfd[0]);
    int status = 0;
    waitpid(pid, &status, 0);

    int crashed = WIFSIGNALED(status) ||
                   (WIFEXITED(status) && WEXITSTATUS(status) == 127);
    if (crashed && expected != NULL && len == 0)
    {
        if (tl_lang_en())
            printf("[FAIL] %s: candidate program crashed / was not executed (status %d)\n",
                   name, status);
        else
            printf("[FAIL] %s: Kandidaten-Programm abgestuerzt/nicht ausgefuehrt (Status %d)\n",
                   name, status);
        if (WIFSIGNALED(status) && WTERMSIG(status) == SIGALRM)
            printf("[REASON] timeout\n"); /* alarm(10) im Kind: Endlosschleife */
        else
            printf("[REASON] crash\n");
        free(out);
        tl_failures++;
        return;
    }
    if (expected == NULL)
        tl_ok(name);
    else
    {
        size_t explen = strlen(expected);
        if (len == explen && (explen == 0 || memcmp(out, expected, explen) == 0))
            tl_ok(name);
        else
        {
            char esc_e[512], esc_g[512];
            tl_esc(esc_e, sizeof(esc_e), expected);
            tl_esc(esc_g, sizeof(esc_g), out);
            if (tl_lang_en())
                printf("[FAIL] %s: stdout expected <<%s>> (%zu bytes), got <<%s>> (%zu bytes)\n",
                       name, esc_e, explen, esc_g, len);
            else
                printf("[FAIL] %s: stdout erwartet <<%s>> (%zu Bytes), erhalten <<%s>> (%zu Bytes)\n",
                       name, esc_e, explen, esc_g, len);
            printf("[REASON] %s\n", tl_diff_kind(out, expected));
            tl_failures++;
        }
    }
    free(out);
}

/* Faengt stdout einer Funktion im Kind-Prozess ab.
 * Rueckgabe: mallocter String (leer wenn keine Ausgabe), NULL wenn das
 * Kind durch ein Signal beendet wurde (Crash/Timeout). */
static TL_UNUSED char *tl_capture(void (*fn)(void *))
{
    int pfd[2];
    if (pipe(pfd) < 0)
        return NULL;
    pid_t pid = fork();
    if (pid < 0)
    {
        close(pfd[0]);
        close(pfd[1]);
        return NULL;
    }
    if (pid == 0)
    {
        alarm(10);
        close(pfd[0]);
        if (dup2(pfd[1], STDOUT_FILENO) < 0)
            _exit(127);
        close(pfd[1]);
        fn(NULL);
        _exit(0);
    }
    close(pfd[1]);
    size_t len = 0;
    char *out = tl_read_all(pfd[0], &len);
    close(pfd[0]);
    int status = 0;
    waitpid(pid, &status, 0);
    if (WIFSIGNALED(status))
    {
        free(out);
        return NULL;
    }
    if (out == NULL)
    {
        out = calloc(1, 1);
        if (out == NULL)
            return NULL;
        out[0] = '\0';
    }
    return out;
}

/* Am Ende jedes Harnesses: Zusammenfassung + Exitcode. */
static int TL_UNUSED tl_summary(void)
{
    if (tl_lang_en())
        printf("---\n%s: %d/%d tests passed\n",
               (tl_failures == 0) ? "SUCCESS" : "FAILED",
               tl_passed, tl_passed + tl_failures);
    else
        printf("---\n%s: %d/%d Tests bestanden\n",
               (tl_failures == 0) ? "ERFOLG" : "FEHLGESCHLAGEN",
               tl_passed, tl_passed + tl_failures);
    return (tl_failures == 0) ? 0 : 1;
}

#endif /* TESTLIB_H */