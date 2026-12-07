#include <stdio.h>

int main() {
    int n, max, min, i, hc, lc;
    int *p;
    int nums[100];

    printf("Number of elements: ");
    scanf("%d", &n);

    printf("Enter the elements: \n");
    for (i = 0; i < n; i++) {
        scanf("%d", &nums[i]);
    }

    p = nums;
    max = *p;
    min = *p;
    hc = 0;
    lc = 0;

    for (i = 1; i < n; i++) {
        int curr = *(p + i);
        if (max < curr) {
            max = curr;
            hc = i;
        }
        if (min > curr) {
            min = curr;
            lc = i;
        }
    }

    nums[hc] = min;
    nums[lc] = max;

    printf("Largest: %d & Smallest: %d\n", max, min);

    printf("\nModified array = ");
    for (i = 0; i < n; i++) {
        printf("%d ", nums[i]);
    }
    printf("\n");

}