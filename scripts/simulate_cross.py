# Simulates the hypothetical biparental cross used as the example on the
# Interpreting-pangenome-outputs wiki page, writing a VCF in the layout expected
# by 'pangenome paint'. The crossovers are specified in TRUTH, so the output of
# 'pangenome paint' can be compared against them.
#
# To regenerate images/pangenome_plot_paint.png, run from an empty directory:
#
#   python /location/of/simulate_cross.py
#   bgzip hypothetical_cross.vcf && tabix hypothetical_cross.vcf.gz
#   python /location/of/variantopia.py pangenome paint -i hypothetical_cross.vcf.gz \
#       -p ParentA ParentB -r ParentB -o hypothetical_cross.paint.tsv
#   python /location/of/variantopia.py pangenome plot paint -i hypothetical_cross.vcf.gz \
#       -t hypothetical_cross.paint.tsv -o pangenome_plot_paint.png --ticks 5000000 --labelSize 10
import numpy as np
rng = np.random.default_rng(42)
MB = 1_000_000
CHROMS = {"chr1": 30*MB, "chr2": 25*MB, "chr3": 20*MB}
NO_MARKERS = {"chr1": (0, 3*MB)}                 # region with no sites at all
PHASE_SWITCH = {"chr2": 12.5*MB}                 # ParentA's assembly swaps haplotypes here
IDENTICAL_B = {"chr3": (6*MB, 12*MB)}            # ParentB's two haplotypes are identical here
# Truth: progeny -> chrom -> ((ParentA start hap, [switches Mb]), (ParentB start hap, [switches Mb]))
TRUTH = {
 "Progeny1": {"chr1": ((1, [15]), (2, [])),       "chr2": ((2, []), (1, [8, 19])),  "chr3": ((1, []), (1, [16]))},
 "Progeny2": {"chr1": ((2, []), (1, [10])),       "chr2": ((1, [17]), (2, [])),     "chr3": ((2, [4]), (2, []))},
 "Progeny3": {"chr1": ((1, [28.8]), (2, [6, 22])),"chr2": ((2, [5]), (1, [])),      "chr3": ((1, [13]), (1, [9]))},
 "Progeny4": {"chr1": ((2, [9, 20]), (1, [])),    "chr2": ((1, []), (2, [14])),     "chr3": ((2, []), (2, [3]))},
 "Progeny5": {"chr1": ((1, []), (2, [18])),       "chr2": ((2, [10, 21]), (1, [6])),"chr3": ((1, [7]), (1, []))},
 "Progeny6": {"chr1": ((2, [12]), (1, [])),       "chr2": ((1, [3]), (2, [])),      "chr3": ((2, []), (2, [17]))},
}
ERROR, MISSING = 0.02, 0.10

def hap_at(pos, startHap, switches):
    return (startHap - 1 + np.searchsorted(np.array(switches) * MB, pos)) % 2

lines = ["##fileformat=VCFv4.2"] + [f"##contig=<ID=reference#0#{c},length={L}>" for c, L in CHROMS.items()] + [
    '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
    '##FORMAT=<ID=GQ,Number=1,Type=Integer,Description="Genotype quality">',
    "\t".join(["#CHROM","POS","ID","REF","ALT","QUAL","FILTER","INFO","FORMAT", *TRUTH, "ParentA", "ParentB"])]
for chrom, length in CHROMS.items():
    pos = np.sort(rng.choice(np.arange(1, length), length // 500, replace=False))
    if chrom in NO_MARKERS:
        lo, hi = NO_MARKERS[chrom]; pos = pos[(pos < lo) | (pos >= hi)]
    A = rng.integers(0, 2, (len(pos), 2))                       # ParentA haplotype alleles
    B = np.stack([np.zeros(len(pos), int), rng.integers(0, 2, len(pos))], 1)  # ParentB: hap1 is the reference
    if chrom in IDENTICAL_B:
        lo, hi = IDENTICAL_B[chrom]; m = (pos >= lo) & (pos < hi); B[m, 1] = 0
    keep = (A.sum(1) + B.sum(1)) > 0                            # every site must carry an ALT allele
    pos, A, B = pos[keep], A[keep], B[keep]
    Avcf = A.copy()
    if chrom in PHASE_SWITCH:
        m = pos > PHASE_SWITCH[chrom]; Avcf[m] = Avcf[m][:, ::-1]
    progenyCols = []
    for name, chromTruth in TRUTH.items():
        (aStart, aSw), (bStart, bSw) = chromTruth[chrom]
        a = A[np.arange(len(pos)), hap_at(pos, aStart, aSw)]
        b = B[np.arange(len(pos)), hap_at(pos, bStart, bSw)]
        gt = np.sort(np.stack([a, b], 1), 1)
        err = rng.random(len(pos)) < ERROR
        gt[err] = np.sort(rng.integers(0, 2, (err.sum(), 2)), 1)
        miss = rng.random(len(pos)) < MISSING
        gq = rng.integers(20, 100, len(pos))
        progenyCols.append([ "./.:." if mi else f"{x}/{y}:{q}" for (x, y), mi, q in zip(gt, miss, gq) ])
    for i, p in enumerate(pos):
        lines.append("\t".join([f"reference#0#{chrom}", str(p), ".", "A", "C", "50", "PASS", ".", "GT:GQ",
                                *[col[i] for col in progenyCols], f"{Avcf[i,0]}|{Avcf[i,1]}:.", f"{B[i,1]}:."]))
open("hypothetical_cross.vcf", "w").write("\n".join(lines) + "\n")
