#!/usr/bin/env python3
"""Erzeugt die Exam-Suiten challenging_python (Rank 05) und indepth_python
(Rank 06) aus den gescrapten Site-Daten (tools/data/rank05.json, rank06.json):
subjects/levelN/<name>/{assignment_en,assignment_de,type,candidate_file,
harness.py}, refs/, tester/{exam.py,testlib.py}, run_tests.sh, Makefile.
Idempotent – mehrfach ausführbar."""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness_extra import EXTRA

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEP = '-' * 80
PYB = os.path.join(ROOT, 'Data', 'python_basic')

CLASS_BASED = {'prefix_dictionary', 'cache_keeper', 'min_heap', 'union_find_system',
               'py_union_find_class'}
SORT_OUT = {'py_prism_detector', 'bridge_finder', 'trie_autocomplete'}
TWO_FUNC = {
    'py_compress_decompress': (['compress', 'compress_string'],
                               ['decompress', 'decompress_string']),
    'pack_strings': (['pack', 'pack_strings'], ['unpack', 'unpack_strings']),
}
FUNC_NAMES = {
    'py_graph_cycle_detector': ['py_graph_cycle_detector', 'graph_cycle_detector'],
    'py_nebular_compressor': ['py_nebular_compressor', 'nebular_compressor'],
    'py_room_scheduler': ['py_room_scheduler', 'room_scheduler'],
    'py_island_matrix_counter': ['island_matrix_counter', 'py_island_matrix_counter'],
    'py_prism_detector': ['prism_detector', 'py_prism_detector'],
    'py_spiral_matrix': ['generate_spiral', 'py_spiral_matrix', 'spiral_matrix'],
    'py_word_ladder': ['word_ladder', 'py_word_ladder'],
    'py_union_find_class': ['UnionFind', 'py_union_find_class'],
    'redundant_link': ['redundant_link'],
    'task_order': ['task_order'],
    'trie_autocomplete': ['trie_autocomplete'],
    'bridge_finder': ['bridge_finder'],
    'cache_keeper': ['CacheKeeper', 'cache_keeper'],
    'min_heap': ['MinHeap', 'min_heap'],
    'union_find_system': ['UnionFind', 'union_find_system'],
    'prefix_dictionary': ['PrefixDictionary', 'prefix_dictionary'],
}
EXAMS = [
    ('challenging_python', os.path.join(ROOT, 'tools', 'data', 'rank05.json'), 5, 4),
    ('indepth_python', os.path.join(ROOT, 'tools', 'data', 'rank06.json'), 6, 5),
]

# ---- testlib-Patch: run_examples_ns + sort_lists in check() ----------------
RUN_EXAMPLES_NS = '''def run_examples_ns(examples, ns, sort_lists=False):
    """Führt Auftrags-Beispiele mit benutzerdefiniertem Namensraum aus
    (mehrere Funktionen oder Klassen). Beispiele mit ';' (Zuweisungen, z. B.
    Klassentests) werden zeilenweise exec't, der letzte Teil per eval.
    sort_lists=True vergleicht Listen ordnungsunabhängig."""
    ns = dict(ns)
    ns.setdefault("__builtins__", __builtins__)
    for expr, expected in examples:
        got = None
        try:
            got = eval(expr, ns)
        except SyntaxError:
            stmts = [s.strip() for s in expr.split(";") if s.strip()]
            try:
                for s in stmts[:-1]:
                    exec(s, ns)
                got = eval(stmts[-1], ns)
            except Exception as e:
                fail(f"{expr}  ->  {type(e).__name__}: {e}")
                continue
        except Exception as e:
            fail(f"{expr}  ->  {type(e).__name__}: {e}")
            continue
        try:
            exp_val = eval(expected, {"__builtins__": {}})
        except Exception:
            exp_val = expected
        check(expr, got, exp_val, sort_lists=sort_lists)


'''


def patch_testlib(path):
    txt = open(path, encoding='utf-8').read()
    if 'run_examples_ns' in txt:
        return  # bereits gepatcht
    a = txt.replace('Rank 03/04', 'Rank 03–06')
    assert a != txt, f'Anker 1 fehlt in {path}'
    txt = a
    a = txt.replace('def check(desc, got, expected):',
                    'def check(desc, got, expected, sort_lists=False):')
    assert a != txt, f'Anker 2 fehlt in {path}'
    txt = a
    old = ('    ok = False\n'
           '    try:\n'
           '        ok = (got == expected) and (type(got) is type(expected))\n'
           '    except Exception:\n'
           '        ok = False')
    new = ('    ok = False\n'
           '    try:\n'
           '        if sort_lists and isinstance(got, list) and isinstance(expected, list):\n'
           '            ok = sorted(got) == sorted(expected)\n'
           '        else:\n'
           '            ok = (got == expected) and (type(got) is type(expected))\n'
           '    except Exception:\n'
           '        ok = False')
    assert old in txt, f'Anker 3 fehlt in {path}'
    txt = txt.replace(old, new)
    assert 'def report(name):' in txt, f'Anker 4 fehlt in {path}'
    txt = txt.replace('def report(name):', RUN_EXAMPLES_NS + '\ndef report(name):')
    open(path, 'w', encoding='utf-8').write(txt)


def assignment_txt(sub, lang):
    name, f = sub['name'], sub['file']
    desc = sub['description'][lang]
    sig = sub.get('signature', '')
    sig_label = 'Function signature:' if lang == 'en' else 'Funktions-Signatur:'
    ex_label = 'Examples:' if lang == 'en' else 'Beispiele:'
    ex_txt = '\n'.join('  %s  ->  %s' % (e['input'], e['output'])
                       for e in sub.get('examples', []))
    return ('Assignment name  : %s\n'
            'Expected files   : %s\n'
            '%s\n'
            '%s\n\n'
            '%s\n%s\n\n'
            '%s\n%s\n'
            % (name, f, SEP, desc, sig_label, sig, ex_label, ex_txt))


def ex_block(sub):
    lines = []
    for e in sub.get('examples', []):
        lines.append('    (%r, %r),' % (e['input'], e['output']))
    return '\n'.join(lines)


TOPO_HARNESS = '''#!/usr/bin/env python3
"""Harness: task_order (Rank 06, Level 1)

    def task_order(n: int, prereqs: list[list[int]]) -> list[int]:

Jede gültige topologische Reihenfolge wird akzeptiert (der Auftrag fixiert
keine eindeutige Reihenfolge); Zyklus → [].

Wird aufgerufen als:  python3 harness.py <kandidat.py>
Exit 0 = alle Tests bestanden, 1 = Fehler.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "tester"))
import testlib

SUBJECT = 'task_order'
FUNC_NAMES = ['task_order']


def is_valid_order(order, n, prereqs):
    """True genau dann, wenn order eine gültige topologische Reihenfolge ist:
    alle Aufgaben exakt einmal und zu jedem Präfix-Paar [a, b] (a benötigt b)
    steht b vor a."""
    if not isinstance(order, list) or len(order) != n:
        return False
    if sorted(order) != list(range(n)):
        return False
    pos = {v: i for i, v in enumerate(order)}
    return all(pos[a] > pos[b] for a, b in prereqs)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: harness.py <candidate.py>\\n")
        sys.exit(1)
    mod = testlib.load_candidate(sys.argv[1])
    func = testlib.resolve_func(mod, *FUNC_NAMES)
    # --- Auftrag: Zyklus → [] ---
    testlib.check("Zyklus → []", func(2, [[0, 1], [1, 0]]), [])
    # --- Auftrags-Beispiele: jede gültige topologische Reihenfolge ---
    testlib.check("2 Aufgaben, 1 Präfix",
                  is_valid_order(func(2, [[1, 0]]), 2, [[1, 0]]), True)
    testlib.check("Diamant",
                  is_valid_order(func(4, [[1, 0], [2, 0], [3, 1], [3, 2]]), 4,
                                 [[1, 0], [2, 0], [3, 1], [3, 2]]), True)
    testlib.check("3 Aufgaben ohne Präfix", is_valid_order(func(3, []), 3, []), True)
    # --- zusätzliche Fälle (handgeprüft) ---
    testlib.check("Kette",
                  is_valid_order(func(4, [[1, 0], [2, 1], [3, 2]]), 4,
                                 [[1, 0], [2, 1], [3, 2]]), True)
    testlib.check("n=0 → []", func(0, []), [])
    testlib.check("unabhängige Paare",
                  is_valid_order(func(5, [[4, 0], [3, 1]]), 5, [[4, 0], [3, 1]]), True)
    testlib.check("self-loop → Zyklus → []", func(2, [[0, 0], [1, 0]]), [])
    testlib.report(SUBJECT)


if __name__ == "__main__":
    main()
'''

MAKEFILE_TMPL = '''# Makefile – Entwicklungshilfe für die %(title)s-Prüfungsumgebung.
#
#   make verify   – alle Harnesses gegen refs/*.py laufen lassen
#   make exam     – die Exam-Prüfung starten
#   make clean    – state/ + ../../WORK/%(exam)s leeren

.PHONY: verify exam clean

verify:
\t./run_tests.sh

## Prüfung starten — leitet an den Root-Launcher weiter (start.sh)
exam:
\t@cd ../.. && ./start.sh %(arg)s

clean:
\trm -rf state ../../WORK/%(exam)s
\t@echo "state/ + ../../WORK/%(exam)s geleert."'''


def harness_text(sub, rank):
    name = sub['name']
    sig = sub.get('signature', '')
    sig0 = sig.splitlines()[0] if sig else ''
    names = FUNC_NAMES.get(name)
    ex = ex_block(sub)
    extra = '\n'.join(EXTRA.get(name, []))
    if name in TWO_FUNC:
        na, nb = TWO_FUNC[name]
        names_line = 'FUNC_NAMES_A = %s\nFUNC_NAMES_B = %s' % (na, nb)
        resolve = ('    fc = testlib.resolve_func(mod, *FUNC_NAMES_A)\n'
                   '    fd = testlib.resolve_func(mod, *FUNC_NAMES_B)\n')
        call = ("    testlib.run_examples_ns(EXAMPLES, {'%s': fc, '%s': fd},"
                " sort_lists=False)\n" % (na[0], nb[0]))
    else:
        names_line = 'FUNC_NAMES = %s' % (names,)
        if name in CLASS_BASED:
            resolve = '    cls = testlib.resolve_func(mod, *FUNC_NAMES)\n'
            call = ("    testlib.run_examples_ns(EXAMPLES, {'%s': cls},"
                    " sort_lists=False)\n" % names[0])
        else:
            resolve = '    func = testlib.resolve_func(mod, *FUNC_NAMES)\n'
            call = ("    testlib.run_examples_ns(EXAMPLES, {'%s': func},"
                    " sort_lists=%s)\n"
                    % (names[0], 'True' if name in SORT_OUT else 'False'))
    head = ('#!/usr/bin/env python3\n'
            '"""Harness: %s (Rank %02d, Level %s)\n\n%s\n\n'
            'Wird aufgerufen als:  python3 harness.py <kandidat.py>\n'
            'Exit 0 = alle Tests bestanden, 1 = Fehler.\n'
            '"""\n'
            'import os\n'
            'import sys\n\n'
            'sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),\n'
            '                                "..", "..", "..", "tester"))\n'
            'import testlib\n\n'
            "SUBJECT = '%s'\n"
            '%s\n\n'
            '# --- Beispiele aus dem Auftrag (42exam.net, Stand 2026-12) ---\n'
            'EXAMPLES = [\n%s\n]\n'
            % (name, rank, sub['level'], sig0, name, names_line, ex))
    body = ('\n\ndef main():\n'
            '    if len(sys.argv) != 2:\n'
            '        sys.stderr.write("Usage: harness.py <candidate.py>\\n")\n'
            '        sys.exit(1)\n'
            '    mod = testlib.load_candidate(sys.argv[1])\n'
            + resolve + call
            + (extra + '\n' if extra else '')
            + '    testlib.report(SUBJECT)\n\n\n'
            'if __name__ == "__main__":\n'
            '    main()\n')
    return head + body


def build(exam, jpath, rank, arg):
    subs = json.load(open(jpath, encoding='utf-8'))
    base = os.path.join(ROOT, 'Data', exam)
    for s in subs:
        d = os.path.join(base, 'subjects', 'level%d' % s['level'], s['name'])
        os.makedirs(d, exist_ok=True)
        for lang in ('en', 'de'):
            with open(os.path.join(d, 'assignment_%s.txt' % lang), 'w',
                      encoding='utf-8') as fh:
                fh.write(assignment_txt(s, lang))
        typ = 'class' if s['name'] in CLASS_BASED else 'function'
        with open(os.path.join(d, 'type'), 'w') as fh:
            fh.write(typ + '\n')
        with open(os.path.join(d, 'candidate_file'), 'w') as fh:
            fh.write(s['file'] + '\n')
        htxt = TOPO_HARNESS if s['name'] == 'task_order' else harness_text(s, rank)
        with open(os.path.join(d, 'harness.py'), 'w', encoding='utf-8') as fh:
            fh.write(htxt)
    os.makedirs(os.path.join(base, 'refs'), exist_ok=True)
    os.makedirs(os.path.join(base, 'tester'), exist_ok=True)
    shutil.copy(os.path.join(PYB, 'tester', 'exam.py'),
                os.path.join(base, 'tester', 'exam.py'))
    shutil.copy(os.path.join(PYB, 'run_tests.sh'),
                os.path.join(base, 'run_tests.sh'))
    shutil.copy(os.path.join(PYB, 'tester', 'testlib.py'),
                os.path.join(base, 'tester', 'testlib.py'))
    title = 'Challenging Python' if rank == 5 else 'In Depth Python'
    with open(os.path.join(base, 'Makefile'), 'w') as fh:
        fh.write(MAKEFILE_TMPL % {'title': title, 'exam': exam, 'arg': arg})
    patch_testlib(os.path.join(base, 'tester', 'testlib.py'))


def main():
    patch_testlib(os.path.join(PYB, 'tester', 'testlib.py'))
    patch_testlib(os.path.join(ROOT, 'Data', 'python_medium', 'tester', 'testlib.py'))
    # exam.py + testlib.py: python_basic ist die einzige Quelle – nach
    # python_medium spiegeln (challenging/indepth erhält build() eine Kopie).
    shutil.copy(os.path.join(PYB, 'tester', 'exam.py'),
                os.path.join(ROOT, 'Data', 'python_medium', 'tester', 'exam.py'))
    shutil.copy(os.path.join(PYB, 'tester', 'testlib.py'),
                os.path.join(ROOT, 'Data', 'python_medium', 'tester', 'testlib.py'))
    for exam, jpath, rank, arg in EXAMS:
        build(exam, jpath, rank, arg)
        n = len(json.load(open(jpath, encoding='utf-8')))
        print('%s: %d subjects erzeugt' % (exam, n))


main()