#include <stdlib.h>
#include <stdio.h>
int main(int argc, char **argv)
{
    if (argc == 4)
    {
        int a = atoi(argv[1]), b = atoi(argv[3]);
        char op = argv[2][0];
        long long r;
        switch (op)
        {
            case '+': r = (long long)a + b; break;
            case '-': r = (long long)a - b; break;
            case '*': r = (long long)a * b; break;
            case '/': r = (b != 0) ? (long long)a / b : 0; break;
            case '%': r = (b != 0) ? (long long)a % b : 0; break;
            default: r = 0; break;
        }
        printf("%lld\n", r);
    }
    else
        printf("\n");
    return 0;
}
