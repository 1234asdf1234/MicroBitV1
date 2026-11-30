#include "MicroBit.h" 

MicroBit uBit;

int main() {
    uBit.init();
    uBit.display.scroll("Bye some World");
    release_fiber();
}

