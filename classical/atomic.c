// P24. Each row is one live x86-64 locked update after a fresh RDSEED result.
// Build with gcc -std=c11 -O2 -mrdseed -Wall -Wextra -Werror.
#define _GNU_SOURCE
#include <cpuid.h>
#include <inttypes.h>
#include <sched.h>
#include <stdalign.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <x86intrin.h>

enum { TRIALS = 262144, ATTEMPTS = 1048576 };

struct cell {
    alignas(128) volatile unsigned char value;
};
static struct cell cells[2];

struct result {
    unsigned char side, seed, early, copy, choice, previous, left, right;
    unsigned int first_tries, second_tries, changed;
    uint64_t read_ticks, update_ticks;
};
static volatile struct result records[TRIALS];

static unsigned int fresh(unsigned int *word) {
    for (unsigned int j = 1; j <= ATTEMPTS; ++j) {
        if (_rdseed32_step(word)) return j;
        _mm_pause();
    }
    return 0;
}

static uint64_t stamp(unsigned int *tag) {
    _mm_mfence();
    _mm_lfence();
    uint64_t t = __rdtscp(tag);
    _mm_lfence();
    return t;
}

static int supported(void) {
    unsigned int a, b, c, d;
    if (!__get_cpuid_count(7, 0, &a, &b, &c, &d) || !(b & bit_RDSEED))
        return 0;
    if (!__get_cpuid(0x80000001, &a, &b, &c, &d) || !(d & (1u << 27)))
        return 0;
    int cpu = sched_getcpu();
    if (cpu < 0 || cpu >= CPU_SETSIZE) return 0;
    cpu_set_t m;
    CPU_ZERO(&m);
    CPU_SET(cpu, &m);
    return sched_setaffinity(0, sizeof m, &m) == 0;
}

static int acquire(int i) {
    volatile struct result *const row = &records[i];
    unsigned int random = 0, a, b, c;
    row->first_tries = fresh(&random);
    if (!row->first_tries) return 1;
    // Top bit is an OR of two source bits. All 256 starting values remain possible.
    unsigned char seed = (random & 127u) | ((random & 384u) ? 128u : 0u);
    unsigned int side = (random >> 9) & 1u;
    volatile unsigned char *original = &cells[side].value;
    volatile unsigned char *spare = &cells[side ^ 1u].value;
    row->side = side;
    row->seed = seed;
    *original = seed;
    *spare = seed;
    _mm_mfence();
    row->early = *original;
    row->copy = *spare;
    uint64_t before = stamp(&a);

    // Only this late byte determines both the map and which cell receives it.
    row->second_tries = fresh(&random);
    if (!row->second_tries) return 2;
    row->choice = (unsigned char)random;
    const uint64_t after = stamp(&b);
    const unsigned int z = row->choice & 127u;
    volatile unsigned char *target = (row->choice & 128u) ? original : spare;
    const unsigned char x = row->early;
    const unsigned char delta = x + 1u - (x & 1u) + 2u * z;
    row->previous = __atomic_fetch_add(target, delta, __ATOMIC_SEQ_CST);
    row->left = *original;
    row->right = *spare;
    const uint64_t final = stamp(&c);
    row->read_ticks = after - before;
    row->update_ticks = final - after;
    row->changed = (a != b || b != c || before >= after || after >= final);
    return 0;
}

static void log_time(const char *label) {
    struct timespec t;
    if (clock_gettime(CLOCK_REALTIME, &t) == 0)
        printf("%s %lld.%09ld\n", label, (long long)t.tv_sec, t.tv_nsec);
    fflush(stdout);
}

int main(int argc, char **argv) {
    if (argc != 2 || !supported()) {
        fprintf(stderr, "Need a new file, RDSEED, RDTSCP and process affinity.\n");
        return 1;
    }
    FILE *out = fopen(argv[1], "wx");
    if (!out) return 2;
    log_time("start");
    int n = 0, status = 0;
    for (; n < TRIALS; ++n) {
        status = acquire(n);
        if (status != 0) break;
    }
    log_time("stop");
    printf("complete %d rdseed_failure_stage %d\n", n, status);
    fputs("row,side,seed,early,copy,choice,previous,original_after,spare_after,"
          "first_tries,second_tries,read_ticks,update_ticks,clock_flag\n", out);
    for (int i = 0; i < n + (status != 0); ++i) {
        const volatile struct result *r = &records[i];
        fprintf(out, "%d,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%" PRIu64 ",%" PRIu64 ",%u\n",
                i, r->side, r->seed, r->early, r->copy, r->choice,
                r->previous, r->left, r->right, r->first_tries, r->second_tries,
                r->read_ticks, r->update_ticks, r->changed);
    }
    int failed = ferror(out);
    if (fclose(out) != 0 || failed) return 3;
    return status != 0 ? 4 : 0;
}
