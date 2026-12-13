int ft_strcmp(char *s1, char *s2)
{
    unsigned char a, b;
    while (1)
    {
        a = (unsigned char)*s1; b = (unsigned char)*s2;
        if (a == 0 && b == 0) return 0;
        if (a != b) return (a < b) ? -1 : 1;
        s1++; s2++;
    }
}
