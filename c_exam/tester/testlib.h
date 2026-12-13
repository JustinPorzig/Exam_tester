/* =========================================================================
 * testlib.h – gemeinsame Test-Helfer für alle Exam-Harnesses.
 *
 * Jedes subjects/levelX/<uebung>/harness.c bindet diese Datei ein und
 * beendet sich mit:  return tl_summary();
 *
 * Konventionen:
 *   [OK]   <testname>      – Test bestanden
 *   [FAIL] <testname> ...  – Test fehlgeschlagen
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
static int tl_total = 0;

static void TL_UNUSED tl_alarm_handler(int sig)
{
    (void)sig;
    const char msg[] = "TIMEOUT: Testlauf abgebrochen (120sueberschreitung).\n";
    ssize_t r = write(STDOUT_FILENO, msg, sizeof(msg) - 1);
    (void)r;
    _exit(1);
}

__attribute__((constructor))
static void TL_UNUSED tl_init(void)
{
    signal(SIGALRM, tl_alarm_handler);
    alarm(120);
}

static const char *TL_UNUSED tl_safe(const char *s)
{
    return (s != NULL) ? s : "(null)";
}

static void TL_UNUSED tl_ok(const char *name)
{
    printf("[OK]   %s\n", name);
    tl_total++;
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
    tl_total++;
}

static void TL_UNUSED tl_check_int(const char *name, long long got, long long expected)
{
    tl_total++;
    if (got == expected)
        tl_ok(name);
    else
    {
        printf("[FAIL] %s: erwartet %lld, erhalten %lld\n", name, expected, got);
        tl_failures++;
    }
}

static void TL_UNUSED tl_check_str(const char *name, const char *got, const char *expected)
{
    tl_total++;
    if (got != NULL && strcmp(got, expected) == 0)
        tl_ok(name);
    else
    {
        printf("[FAIL] %s: erwartet <<%s>>, erhalten <<%s>>\n",
               name, tl_safe(expected), tl_safe(got));
        tl_failures++;
    }
}

static void TL_UNUSED tl_check_mem(const char *name, const void *got,
                                   const void *expected, size_t n)
{
    tl_total++;
    if (got != NULL && memcmp(got, expected, n) == 0)
        tl_ok(name);
    else
    {
        printf("[FAIL] %s: Speicher ungleich (%zu Bytes)\n", name, n);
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
    tl_total++;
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
        printf("[FAIL] %s: Kandidaten-Programm abgestuerzt/nicht ausgefuehrt (Status %d)\n",
               name, status);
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
            printf("[FAIL] %s: stdout erwartet <<%s>> (%zu Bytes), erhalten <<%s>> (%zu Bytes)\n",
                   name, tl_safe(expected), explen, tl_safe(out), len);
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
    printf("---\n%s: %d/%d Tests bestanden\n",
           (tl_failures == 0) ? "ERFOLG" : "FEHLGESCHLAGEN",
           tl_total - tl_failures, tl_total);
    return (tl_failures == 0) ? 0 : 1;
}

#endif /* TESTLIB_H */