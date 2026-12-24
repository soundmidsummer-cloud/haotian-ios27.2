/* The thermal model has no display service or live diagnostics thread. */
#include <stdint.h>
uint32_t hakios_fb_swaps_shown(void) { return 0; }
unsigned hakios_scmi_perf_status(unsigned domain, uint32_t *cur, uint32_t *top,
                                 uint32_t *cap, uint32_t *busy) { return 0; }
