/* SPDX-License-Identifier: MIT */
/* Haiku mmap treats an out-of-range hint as a hard error. Firefox asks
 * for a 46-bit hint for the 2 GiB JIT reservation. Retry with no hint.
 */
#include <dlfcn.h>
#include <errno.h>
#include <sys/mman.h>
typedef void *(*mmap_fn)(void *, size_t, int, int, int, off_t);
void *mmap(void *addr, size_t len, int prot, int flags, int fd, off_t off) {
	static mmap_fn real;
	if (!real)
		real = (mmap_fn)dlsym(RTLD_NEXT, "mmap");
	void *p = real(addr, len, prot, flags, fd, off);
	if (p == MAP_FAILED && addr != 0 && (flags & MAP_FIXED) == 0) {
		int err = errno;
		p = real(0, len, prot, flags, fd, off);
		if (p == MAP_FAILED)
			errno = err;
	}
	return p;
}
