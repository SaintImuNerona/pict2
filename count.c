#include <stdio.h>

int main() {
    int bl = 0, tb = 0, nl = 0;
    char ch;

    printf("Enter text(press Ctrl+D to end input): ");

    while ((ch = getchar()) != EOF) {
        if (ch == ' ') {
            bl++;
        } else if  (ch == '\t') {
            tb++;
        } else if (ch == '\n') {
            nl++;
        }
    }

    printf("Blanks = %d, Tabs = %d, New lines = %d\n", bl, tb, nl);
    return 0;
}