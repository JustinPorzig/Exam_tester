char *ft_strpbrk(char *s, char *accept)
{
    for (; *s; s++) for (const char *a = accept; *a; a++) if (*a == *s) return (char *)s;
    return 0;
}
