#include <stdio.h>
#include <string.h>


int main() {
	char name[50];
	
	printf("Enter your name: ");
	fgets(name, sizeof(name), stdin);

	strcspn(name, "/n");

	printf("Hello %s\n", name);
}
