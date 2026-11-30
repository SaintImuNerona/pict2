#include <stdio.h>

struct Student {
    int marks;
};

int main()
{
    int a = 16, b = 3;
    int x = 8;
    int arr[3] = {40, 20, 30};
    int *ptr = &a;
    struct Student s = {90};

	// Arithmetic Operators
    printf("Arithmetic Operators: \n");
    printf("a + b = %d\n", a + b);
    printf("a - b = %d\n", a - b);
    printf("a * b = %d\n", a * b);
    printf("a / b = %d\n", a / b);
    printf("a %% b = %d\n\n", a % b);

	//Relational Operators
    printf("Relational Operators: \n");
    printf("a > b = %d\n", a > b);
    printf("a < b = %d\n", a < b);
    printf("a >= b = %d\n", a >= b);
    printf("a <= b = %d\n", a <= b);
    printf("a == b = %d\n", a == b);
    printf("a != b = %d\n\n", a != b);

	//Relational Operators
    printf("Logical Operators: ");
    printf(" (a > b) && (b > 0) = %d\n", (a > b) && (b > 0));
    printf(" (a < b) || (b > 0) = %d\n", (a < b) || (b > 0));
    printf("!(a > b) = %d\n\n", !(a > b));
    
    
    //Assignment Operators
    printf("Assignment Operators: \n");
    x = 5;
    printf("x = %d\n", x);

    x += 2;
    printf("x += 2 -> %d\n", x);

    x -= 1;
    printf("x -= 1 -> %d\n", x);

    x *= 3;
    printf("x *= 3 -> %d\n", x);

    x /= 2;
    printf("x /= 2 -> %d\n", x);

    x %= 4;
    printf("x %%= 4 -> %d\n\n", x);

	//Increment/Decrement
    printf("Increment/Decrement: \n");
    x = 5;
    printf("x++ = %d\n", x++);
    printf("After x++: %d\n", x);
    printf("++x = %d\n", ++x);
    printf("x-- = %d\n", x--);
    printf("--x = %d\n\n", --x);

	//Increment/Decrement
    printf("Increment/Decrement: \n");
    printf("a & b = %d\n", a & b);
    printf("a | b = %d\n", a | b);
    printf("a ^ b = %d\n", a ^ b);
    printf("~b    = %d\n", ~b);
    printf("a << 1 = %d\n", a << 1);
    printf("a >> 1 = %d\n\n", a >> 1);

	//Conditional Operator
    printf("Conditional Operator: \n");
    printf("Larger number = %d\n\n", (a > b) ? a : b);

	//sizeof Operators
    printf("sizeof Operators: \n");
    printf("Size of int = %zu bytes\n\n", sizeof(int));

	//Comma Operators
    int p, q;
    p = (q = 2, q + 3);
    printf("Comma Operators: \n");
    printf("p = %d, q = %d\n\n", p, q);
    
    //Pointer Operators
    printf("Pointer Operators: \n");
    printf("Address of a = %p\n", (void *) &a);
    printf("Value through ptr = %d\n\n", *ptr);
    
    

    return 0;
}
