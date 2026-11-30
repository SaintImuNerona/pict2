#include <stdio.h>
#include <string.h>

int main() {
	int a, b, c;
	float avg;
	
	printf("Enter 3 numbers: ");
	scanf("a = %d,b = %d,c = %d", &a, &b, &c);
	
	avg = (a + b + c) / 3.00;
	
	printf("Average = %.2f\n", avg);
	
	return 0;
}

	/*
	int amount;
	printf("enter amount: ");
	scanf("%d", &amount);
	
	printf("%d\n", amount);
	*/

