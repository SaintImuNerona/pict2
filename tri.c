#include <stdio.h>

int main() {
    double a, b, c;

    printf("Enter 3 angles: ");
    scanf("%lf %lf %lf", &a, &b, &c);

    if (a > 0  && b > 0 && c > 0 && a + b + c == 180) {
        printf("Triangle is Valid\n");
        if ( a == 90 || b == 90 || c == 90) {
            printf("Triangle is right angle triangle\n");
        } else if ( a > 90 || b > 90 || c > 90){
            printf("Triangle is obtuse angle triangle\n");
        } else {
            printf("Triangle is acute angle triangle\n");
        }
    } else {
        printf("Triangle is invalid\n");
    }
    return 0;
}