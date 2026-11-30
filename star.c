#include <stdio.h>
#include <stdlib.h>

int main() {
    int n, i, j;

    printf("Enter number: ");
    scanf("%d", &n);

    for (i = 1; i <= (2*n - 1); i++ ) {
        int c = n - abs(n - i);

        for (j = 1; j <= c; j++) {
            printf("*");
        }
        printf("\n");
    }

    return 0;
}