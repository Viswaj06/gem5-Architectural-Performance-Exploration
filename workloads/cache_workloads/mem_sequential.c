#include <stdio.h>
int main() {
    int arr[1000000];
    for(int i=0;i<1000000;i++) arr[i] = i;
    int sum = 0;
    for(int i=0;i<1000000;i++) sum += arr[i];
    printf("%d\n", sum);
    return 0;
}
