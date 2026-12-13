/* =========================================================================
 * types.h – kanonische Struct-Definitionen für Listen-/Feld-Subjects.
 *
 * Subjects wie ft_list_size, ft_list_foreach, ft_list_remove_if,
 * sort_list und flood_fill verlangen, dass der Kandidat die Struktur
 * selbst definiert (bzw. eine Header-Datei einreicht). Die Harnesses
 * verwenden GENAU diese Definitionen – Kandidaten müssen strukturkompatibel
 * sein (Felder in dieser Reihenfolge!).
 * ========================================================================= */
#ifndef EXAM_TYPES_H
#define EXAM_TYPES_H

typedef struct s_list
{
    struct s_list *next;
    void          *data;
}               t_list;

typedef struct s_point
{
    int           x;
    int           y;
}               t_point;

#endif /* EXAM_TYPES_H */