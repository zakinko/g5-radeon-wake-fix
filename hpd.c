/*
 * Keep the Radeon driver from answering its own DDC traffic.
 *
 * Driving the DDC lines disturbs the hot plug sense line, which raises
 * the hot plug interrupt.  The driver takes that for a new monitor and
 * probes the connectors, over DDC again, and so on forever.  Drop the hot
 * plug interrupts that arrive just after DDC was driven.
 *
 * Each head runs its own instance of the driver with its own data, and
 * one head's DDC raises the other's interrupt, so the time of the last
 * access is kept on the card, as the driver does with BIOS_1_SCRATCH to
 * lock one head against the other.
 */
typedef unsigned int u32;
typedef unsigned char u8;
register u8 *toc __asm("r2");

#define	TOC_OLDEND	7400	/* end of the driver's own data */

#define	BIOS_7_SCRATCH	0x2c	/* not used by the driver */

struct state {
	u32	ndrop, npass;	/* for inspection only */
};
#define	STATE	((volatile struct state *)(toc + TOC_OLDEND))

int ddcset(void *, u32, u32);
int hpd(void *);
u32 rd(u32);
void wr(u32, u32);

/* Time base in units of 2^25 ticks, 1.007 s at 33.3 MHz. */
static u32
now(void)
{
	u32 hi, lo, again;

	do {
		__asm volatile("mftbu %0; mftb %1; mftbu %2"
		    : "=r"(hi), "=r"(lo), "=r"(again));
	} while (hi != again);
	return hi << 7 | lo >> 25;
}

/* Called in place of the DDC line write. */
int
h_ddc(void *a, u32 b, u32 c)
{
	wr(BIOS_7_SCRATCH, now());
	return ddcset(a, b, c);
}

/* Called in place of the hot plug handler, from interrupt context. */
int
h_hpd(void *ctx)
{
	if (now() - rd(BIOS_7_SCRATCH) <= 1) {
		STATE->ndrop++;
		return 0;
	}
	STATE->npass++;
	return hpd(ctx);
}
