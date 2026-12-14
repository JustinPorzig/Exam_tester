/* Harness: sort_list (Level 4, Funktion)
 * t_list *sort_list(t_list *lst, int (*cmp)(int, int));
 * Der Kandidat reicht sort_list.c ein (inkl. #include "list.h"). */
#include "testlib.h"
#include "types.h"

t_list *sort_list(t_list *lst, int (*cmp)(int, int));

static int cmp_asc(int a, int b)
{
    return (a < b) ? 1 : 0;
}

static int cmp_desc(int a, int b)
{
    return (a > b) ? 1 : 0;
}

static t_list *make_int_list(const int *vals, int n)
{
    t_list *head = NULL;
    for (int i = n - 1; i >= 0; i--)
    {
        t_list *node = malloc(sizeof(t_list));
        node->data = malloc(sizeof(int));
        *(int *)node->data = vals[i];
        node->next = head;
        head = node;
    }
    return head;
}

static int list_to_array(t_list *l, int *out, int max)
{
    int n = 0;
    while (l != NULL && n < max)
    {
        out[n++] = *(int *)l->data;
        l = l->next;
    }
    return n;
}

static void free_list(t_list *l)
{
    while (l != NULL)
    {
        t_list *next = l->next;
        free(l->data);
        free(l);
        l = next;
    }
}

int main(void)
{
    int vals1[] = {3, 1, 4, 1, 5, 9, 2, 6};
    t_list *l1 = make_int_list(vals1, 8);
    t_list *s1 = sort_list(l1, cmp_asc);
    int arr1[8];
    int n1 = list_to_array(s1, arr1, 8);
    int expect1[] = {1, 1, 2, 3, 4, 5, 6, 9};
    tl_check_int("sort_list: aufsteigend, Länge", n1, 8);
    tl_check_mem("sort_list: aufsteigend, Werte", arr1, expect1, sizeof(expect1));
    free_list(s1);

    int vals2[] = {1, 2, 3};
    t_list *l2 = make_int_list(vals2, 3);
    t_list *s2 = sort_list(l2, cmp_desc);
    int arr2[3];
    int n2 = list_to_array(s2, arr2, 3);
    int expect2[] = {3, 2, 1};
    tl_check_int("sort_list: absteigend, Länge", n2, 3);
    tl_check_mem("sort_list: absteigend, Werte", arr2, expect2, sizeof(expect2));
    free_list(s2);

    /* leere Liste */
    t_list *s3 = sort_list(NULL, cmp_asc);
    tl_check_int("sort_list: NULL -> NULL", (long long)(s3 == NULL), 1);

    /* 1 Element */
    int vals4[] = {42};
    t_list *l4 = make_int_list(vals4, 1);
    t_list *s4 = sort_list(l4, cmp_asc);
    int arr4[1];
    int n4 = list_to_array(s4, arr4, 1);
    tl_check_int("sort_list: 1 Element", n4, 1);
    tl_check_int("sort_list: 1 Element Wert", arr4[0], 42);
    free_list(s4);

    return tl_summary();
}