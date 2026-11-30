#include <stdio.h>
#include <math.h>

int main() {
	float p, r, si, ci;
	int t;
	
	printf("Enter principal: ");
	scanf("%f", &p);
	
	printf("Enter rate of interest: ");
	scanf("%f", &r);
	
	printf("Enter time(in years): ");
	scanf("%d", &t);
	
	si = (p * r * t) / 100;
	
	ci = p * pow((1 + r / 100), t) - p;
	
	printf("Simple interest: %.2f\n", si);
	printf("Compound interest: %.2f\n", ci);

	
	return 0;
}


