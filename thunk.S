/* Thunks from SVR4 code to the driver's PowerOpen code. */
#define T(n)					\
	.globl n; n:				\
	mflr 0; stw 0,4(1); stwu 1,-128(1);	\
	bl d_##n;					\
	lwz 0,132(1); addi 1,1,128; mtlr 0; blr
	.text
T(rd)		/* 0x3c804e70 */
T(wr)		/* 0x3c804dc8 */
T(ddcset)	/* 0x3c8024ec */
T(hpd)		/* 0x3c7fffec */
