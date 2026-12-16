# -*- coding: utf-8 -*-
"""Zusätzliche, handgeprüfte Testfälle pro Subject (Code-Zeilen für main()).

Variablen je Harness-Typ: func (Einzel-Funktion), fc/fd (Zwei-Funktionen),
cls (Klasse). Jede Zeile ist ein vollständiges Python-Statement mit
4-Leerzeichen-Einrückung (wird direkt in main() eingefügt)."""

EXTRA = {
    # ---------------- Rank 05: Challenging Python ----------------
    'py_compress_decompress': [
        '    testlib.check("compress aaa", fc("aaa"), "a3")',
        '    testlib.check("compress abc (keine Läufe)", fc("abc"), "abc")',
        '    testlib.check("compress aaabb", fc("aaabb"), "a3b2")',
        '    testlib.check("decompress a3b2", fd("a3b2"), "aaabb")',
        '    testlib.check("decompress abc (ohne Zahlen)", fd("abc"), "abc")',
        '    testlib.check("decompress a12b (mehrstellig)", fd("a12b"), "a" * 12 + "b")',
        '    testlib.check("roundtrip", fd(fc("aabbbaaa")), "aabbbaaa")',
    ],
    'py_graph_cycle_detector': [
        '    testlib.check("self-loop → True", func({0: [0]}), True)',
        '    testlib.check("zwei Komponenten, eine zyklisch", func({0: [1], 1: [0], 2: [3], 3: []}), True)',
        '    testlib.check("azyklische Kette", func({0: [1], 1: [2], 2: [3]}), False)',
        '    testlib.check("Knoten ohne Kanten", func({0: [], 1: []}), False)',
    ],
    'py_nebular_compressor': [
        '    testlib.check("compress aaaa", func("compress", "aaaa"), "a4")',
        '    testlib.check("compress aabb", func("compress", "aabb"), "a2b2")',
        '    testlib.check("decompress a4", func("decompress", "a4"), "aaaa")',
        '    testlib.check("decompress a2b2", func("decompress", "a2b2"), "aabb")',
        '    testlib.check("roundtrip 13 a", func("decompress", func("compress", "a" * 13)), "a" * 13)',
        '    testlib.check("leere action → Error", func("", "abc"), "Error")',
    ],
    'py_room_scheduler': [
        '    testlib.check("eine Sitzung", func([[5, 10]]), {"rooms_needed": 1, "room_assignments": {0: [[5, 10]]}})',
        '    testlib.check("alle überlappen → 3 rooms", func([[0, 5], [1, 5], [2, 6]])["rooms_needed"], 3)',
        '    testlib.check("angrenzende Intervalle teilen sich room", func([[0, 5], [5, 10]]), {"rooms_needed": 1, "room_assignments": {0: [[0, 5], [5, 10]]}})',
    ],
    'py_island_matrix_counter': [
        '    testlib.check("nur Wasser", func([["0", "0"], ["0", "0"]]), 0)',
        '    testlib.check("nur Land", func([["1", "1", "1"], ["1", "1", "1"]]), 1)',
        '    testlib.check("diagonal ≠ verbunden", func([["1", "0"], ["0", "1"]]), 2)',
        '    testlib.check("leere Zeile", func([[]]), 0)',
    ],
    'py_prism_detector': [
        '    testlib.check("leeres pattern → []", func(["AB"], ""), [])',
        '    testlib.check("leeres grid → []", func([], "AB"), [])',
        '    testlib.check("D1-Diagonale", sorted(func(["A.", ".A"], "AA")), sorted([(0, 0, "D1"), (1, 1, "D1-")]))',
        '    testlib.check("D2-Diagonale", sorted(func([".A", "A."], "AA")), sorted([(0, 1, "D2"), (1, 0, "D2-")]))',
    ],
    'py_spiral_matrix': [
        '    testlib.check("n=2", func(2), [[1, 2], [4, 3]])',
        '    testlib.check("n=4", func(4), [[1, 2, 3, 4], [12, 13, 14, 5], [11, 16, 15, 6], [10, 9, 8, 7]])',
        '    testlib.check("n=0", func(0), [])',
    ],
    'py_word_ladder': [
        '    testlib.check("hot→dot (2 Wörter)", func("hot", "dot", ["hot", "dot", "dog"]), 2)',
        '    testlib.check("endwort fehlt → 0", func("a", "c", ["b"]), 0)',
        '    testlib.check("leere liste → 0", func("hit", "cog", []), 0)',
        '    testlib.check("hit→cog minimal", func("hit", "cog", ["hot", "dot", "dog", "cog"]), 5)',
    ],
    'py_union_find_class': [
        # Konstruktor ohne Argumente (anders als Rank-06 union_find_system mit
        # cls(n)). Die Seite markiert das Subject als unverified – der Rückgabe-
        # typ von union ist offen (bool vs. None) und wird bewusst NICHT geprüft.
        '    uf = cls()',
        '    uf.union(1, 2)',
        '    testlib.check("connected(1, 2) nach union → True", uf.connected(1, 2), True)',
        '    testlib.check("connected(1, 3) ohne union → False", uf.connected(1, 3), False)',
        '    uf.union(2, 3)',
        '    testlib.check("transitiver Merge: connected(1, 3)", uf.connected(1, 3), True)',
        '    testlib.check("selbst verbunden: connected(4, 4)", uf.connected(4, 4), True)',
        '    testlib.check("ungesehenes Element getrennt: connected(1, 7)", uf.connected(1, 7), False)',
        '    testlib.check("find gleich für verbundene Elemente", uf.find(1) == uf.find(3), True)',
        '    testlib.check("find verschieden für getrennte Mengen", uf.find(1) != uf.find(7), True)',
        '    testlib.check("find idempotent", uf.find(uf.find(1)) == uf.find(1), True)',
    ],
    # ---------------- Rank 06: In Depth Python ----------------
    'pack_strings': [
        '    testlib.check("pack gibt str zurück", isinstance(fc(["a"]), str), True)',
        '    testlib.check("roundtrip leere strings", fd(fc(["", "", ""])), ["", "", ""])',
        '    testlib.check("roundtrip lang", fd(fc(["x" * 1000, "", "y" * 7])), ["x" * 1000, "", "y" * 7])',
        '    testlib.check("roundtrip unicode", fd(fc(["héllo", "wörld", "42"])), ["héllo", "wörld", "42"])',
    ],
    'prefix_dictionary': [
        '    d0 = cls()',
        '    testlib.check("leer: search → False", d0.search("x"), False)',
        '    testlib.check("leer: starts_with → False", d0.starts_with("x"), False)',
        '    d = cls()',
        '    for w in ("car", "cart", "cartoon"):',
        '        d.insert(w)',
        '    testlib.check("search exaktes wort", d.search("cart"), True)',
        '    testlib.check("search kein wort → False", d.search("ca"), False)',
        '    testlib.check("starts_with präfix", d.starts_with("car"), True)',
        '    testlib.check("starts_with unbekannt → False", d.starts_with("zz"), False)',
        '    d.insert("car")',
        '    testlib.check("doppeltes insert", d.search("car"), True)',
    ],
    'redundant_link': [
        '    testlib.check("doppelte Kante", func([[1, 2], [2, 3], [1, 2]]), [1, 2])',
        '    testlib.check("größere Schleife", func([[1, 2], [2, 3], [3, 4], [4, 5], [1, 3]]), [1, 3])',
    ],
    'trie_autocomplete': [
        '    testlib.check("kein match → []", func(["abc"], "xyz"), [])',
        '    testlib.check("leere wörterliste → []", func([], "a"), [])',
        '    testlib.check("präfix aab", func(["aaa", "aab", "aaba"], "aab"), ["aab", "aaba"])',
    ],
    'bridge_finder': [
        '    testlib.check("isolierte knoten", func({0: [], 1: []}), [])',
        '    testlib.check("einzelner knoten", func({0: []}), [])',
        '    testlib.check("zwei komponenten, beide brücken", func({0: [1], 1: [0], 2: [3], 3: [2]}), [(0, 1), (2, 3)])',
    ],
    'cache_keeper': [
        '    c0 = cls(1)',
        '    c0.put(1, 1)',
        '    c0.put(2, 2)',
        '    testlib.check("capacity 1 verdrängt", c0.get(1), -1)',
        '    c = cls(2)',
        '    testlib.check("miss → -1", c.get(7), -1)',
        '    c.put(1, 1)',
        '    c.put(1, 5)',
        '    testlib.check("update vorhandenen keys", c.get(1), 5)',
    ],
    'min_heap': [
        '    h = cls()',
        '    for v in (5, 3, 8, 1, 9, 2):',
        '        h.push(v)',
        '    testlib.check("pop-Reihenfolge aufsteigend", [h.pop() for _ in range(6)], [1, 2, 3, 5, 8, 9])',
        '    h2 = cls()',
        '    h2.push(7)',
        '    h2.push(7)',
        '    testlib.check("duplicates", [h2.pop(), h2.pop(), h2.pop()], [7, 7, None])',
        '    testlib.check("size nach pops", h2.size(), 0)',
        '    h3 = cls()',
        '    h3.push(4)',
        '    testlib.check("peek-wert", h3.peek(), 4)',
        '    testlib.check("peek entfernt nicht", h3.size(), 1)',
        '    testlib.check("pop leert", h3.pop(), 4)',
        '    testlib.check("pop auf leer → None", h3.pop(), None)',
    ],
    'union_find_system': [
        '    uf = cls(4)',
        '    uf.union(0, 1)',
        '    uf.union(2, 3)',
        '    testlib.check("getrennte mengen", uf.connected(0, 3), False)',
        '    testlib.check("union verbindet → True", uf.union(1, 2), True)',
        '    testlib.check("erneute union gleicher menge → False", uf.union(0, 3), False)',
        '    testlib.check("connected nach merge", uf.connected(0, 3), True)',
        '    testlib.check("self connected", cls(1).connected(0, 0), True)',
    ],
}