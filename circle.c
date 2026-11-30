#include <stdio.h>
#include <math.h>

int main() {
	float radius, area, circumference;
	const float PI = 3.14;
	
	printf("Enter radius of circle: ");
	scanf("%f", &radius);
	
	area = PI * pow(radius, 2);
	
	circumference = 2 * PI * radius;
	
	printf("Circumference = %.2f units, Area = %.2f sq. units\n", circumference, area);
	return 0;
}

