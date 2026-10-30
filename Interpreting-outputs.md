# Interpreting outputs

The pages in this section describe the format of variantopia's output files, and how to interpret them. The [Using variantopia](Using-variantopia) pages describe how to run each mode, and which files it produces.

- [pangenome](Interpreting-pangenome-outputs): the haplotype blocks of [pangenome paint](pangenome#pangenome-paint), with guidance on crossovers, marker support, phase switch corrections and regions that cannot be painted; and how to read the circos plot of [pangenome plot paint](pangenome#pangenome-plot-paint).
- [PLINK](Interpreting-PLINK-outputs): the PCA of [plink pca](plink#plink-pca) and the kinship estimates and pedigree checks of [plink king](plink#plink-king), with suggestions for interpreting sample structure, SNP loadings, failed pedigree checks and degrees of relationship.
- [SAIGE](Interpreting-SAIGE-outputs): the PC calibration of [saige calibrate](saige#saige-calibrate), with guidance on choosing PC covariates; the association results of [saige gwas](saige#saige-gwas), and the plots, regions, clumps, lead variant inspections and gene annotations of [saige summarise](saige#saige-summarise).

## Re-making plots as PDFs

variantopia draws its plots as PNG images. For a publication, you may prefer a PDF instead, whose text, lines and axes can be edited as vector graphics (e.g., in Inkscape or Adobe Illustrator).

Each mode that draws plots also writes a shell script that re-makes them with the same R command and arguments. These are:

| Mode | Shell script |
|---|---|
| [plink pca](plink#plink-pca) | `<prefix>.pca.plot.sh` |
| [plink king](plink#plink-king) | `<prefix>.king.plot.sh` |
| [saige calibrate](saige#saige-calibrate) | `<prefix>.pc_calibration.plot.sh` |
| [saige summarise](saige#saige-summarise) | `summarise/<prefix>.plot.sh` |

Each argument is on its own line. To make PDFs, change its last line from `--format png` to `--format pdf` and run it:

```
bash pca/prefix.pca.plot.sh
```

The PDFs are written alongside the PNGs, which are left unchanged. Other arguments, such as `--title`, can be changed in the same way (see the script's help with `Rscript <script> --help`), but note that the script then overwrites any other files it writes; for `saige summarise`, these are the top hits, per-chromosome λ<sub>GC</sub> and regions tables, which change if `--suggestive`, `--region_p`, `--region_gap` or `--top_n` are changed.

Plots of millions of points, such as Manhattan plots and SNP loadings, would make PDFs too large to edit comfortably. In these, the dense points are embedded as an image (at `--raster_dpi`, by default 300 dpi), while the axes, labels, threshold lines and text remain vectors; in a Manhattan plot, the points above its lowest threshold line also remain vectors. Give `--raster_dpi 0` to keep every point as a vector. This needs the R package png.

The scripts give the locations of their inputs and of R as full paths, so they need editing if the files are moved.
