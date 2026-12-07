#include <stdio.h>

int main() {
    int r, c, i, j;

    printf("Enter number of rows & columns: ");
    scanf("%d %d", &r, &c);

    int a[r][c], b[r][c];
    int add[r][c], trans[c][r];
    int pro[r][c];

    printf("Enter entries of matrix A: \n");
    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            scanf("%d", &a[i][j]);
        }
    }
    printf("\n");

    printf("Enter entries of matrix B: \n");
    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            scanf("%d", &b[i][j]);
        }
    }
    printf("\n");

    printf("Matrix A: \n");
    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            printf("%d ", a[i][j]);
        }
        printf("\n");
    }
    printf("\n");

    printf("Matrix B: \n");
    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            printf("%d ", b[i][j]);
        }
        printf("\n");
    }
    printf("\n");

    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            add[i][j] = a[i][j] + b[i][j];
        }
    }

    printf("Addition of matrix A & B: \n");
    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            printf("%d ", add[i][j]);
        }
        printf("\n");
    }
    printf("\n");

    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            trans[j][i] = a[i][j];
        }
    }
    
    printf("Transpose of matrix A: \n");
    for (i = 0; i < c; i++) {
        for (j = 0; j < r; j++) {
            printf("%d ", trans[i][j]);
        }
        printf("\n");
    }
    printf("\n");

    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            pro[i][j] = 0;
            for (int k = 0; k < c; k++) {
                pro[i][j] += a[i][k] *b[k][j];
            }
        }
    }
    printf("\n");

    printf("Product of matrix A & B: \n");
    for (i = 0; i < r; i++) {
        for (j = 0; j < c; j++) {
            printf("%d ", pro[i][j]);
        }
        printf("\n");
    }
    printf("\n");

}