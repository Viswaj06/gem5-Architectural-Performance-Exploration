#include <stdio.h>
#include <stdlib.h>

int main() {
    int size = 5 * 1024 * 1024;   // ~5 million elements (~20MB)
    int *arr = malloc(size * sizeof(int));

    if (!arr) return 0;

    // Initialize
    for (int i = 0; i < size; i++)
        arr[i] = i;

    long long sum = 0;

    // RANDOM ACCESS → destroys locality → stresses cache
    for (int i = 0; i < size; i++) {
        int idx = rand() % size;
        sum += arr[idx];
    }

    printf("%lld\n", sum);

    free(arr);
    return 0;
}
