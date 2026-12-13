// Linux shared-memory observation for P28. Build as a small process-local library.
#include <stdatomic.h>
#include <stdint.h>
#include <x86intrin.h>

int draw_one(void) {
    unsigned int r;
    for (int i = 0; i < 1048576; ++i) {
        if (_rdseed32_step(&r))
            return (int)((r & 3u) | ((r & 12u) ? 4u : 0u));
        _mm_pause();
    }
    return -1;
}

uint8_t change(unsigned char *dst, unsigned char early, unsigned char z) {
    // Add once. The carrier is the low three bits. Retain the carry in the file.
    unsigned char delta = (early & 6u) + 1u + 2u * z;
    return __atomic_fetch_add(dst, delta, __ATOMIC_SEQ_CST);
}
