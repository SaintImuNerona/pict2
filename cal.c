#include <stdio.h>
#include <math.h>

int gcd(int a, int b) {
    while (b != 0) {
        int temp = b;
        b = a % b;
        a = temp;
    } 
    return a;
}

int main() {
    double num1, num2, sum, diff, pro, div;
    int rem;
    char opt;

    printf("Enter 2 numbers: ");
    scanf("%lf %lf", &num1, &num2);

    printf("Enter opt(+, -, *, /, %%): ");
    scanf(" %c", &opt);

    if (opt == '+') {
        sum = num1 + num2;
        printf("Sum: %.2lf\n", sum);
    } else if (opt == '-') {
        diff = num1 - num2;
        printf("Difference: %.2lf\n", diff);
    } else if (opt == '*') {
        pro = num1 * num2;
        printf("Product: %.2lf\n", pro);
    } else if (opt == '/') {
        if (num2 == 0) {
            printf("Math Error! Can't divide by 0!!\n");
        } else {
            div = (float)num1 / num2;
            printf("Division: %.2lf\n", div);
        }
    } else if (opt == '%') {
        if ( num1 == (int)num1 && num2 == (int)num2) {
            if ( num2 != 0) {
                rem = (int)num1 % (int)num2;
                printf("Remainder: %d\n", rem);
            } else {
                printf("Modulo after divided by 0 is not defined\n");
            }
        } else {
            printf("Can't find remainder for floating point values\n");
        }
    } else {
        printf("Invalid Operator!\n");
        printf("Plz Enter Valid operator again!!\n");
    }
    
    printf("gcd: %d\n", gcd((int)num1, (int)num2));
    return 0;
}

