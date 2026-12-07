#include <stdio.h>

int main() {
    double x = 1.0;

    for(int i=0;i<1000000;i++)
        x = x * 1.000001;

    printf("%f\n", x);
    return 0;
}
