# Installing conda

If you are unfamiliar with running Python programs, a great starting point is to use **conda**. Conda provides easy access to program packages, and allows for virtual environments to be created to ensure compatibility of programs within these environments.

Conda is available on all operating systems, and can be obtained as the main ***Anaconda distribution*** or as ***Miniconda***. The main distribution comes with most packages that variantopia relies upon, however there may be licensing constraints since it makes use of packages that are part of the official Anaconda channel. Miniconda, on the other hand, avoids the use of packages on this channel and, if you stick to community channels like **conda-forge** or **bioconda**, you can use conda without licensing concerns. Refer to the [Anaconda FAQ](https://www.anaconda.com/pricing/terms-of-service-faqs) site if you think there's any chance this might apply to you.

For help with installing this, see the [Anaconda documentation](https://www.anaconda.com/docs/getting-started/getting-started).

# Setting up a conda environment for variantopia

First, configure your conda channel to ensure that you are obtaining public channel packages, and avoid any licensing issues. This may not be a concern for you, but if it's just as easy, why not?

```
conda config --add channels bioconda
conda config --add channels conda-forge
conda config --set channel_priority strict
```

Now, run the below commands to set up a new environment for running variantopia.

```
conda create -n variantopia -c conda-forge -c bioconda \
    python biopython numpy pandas matplotlib plotly pycirclize scipy zlib xz \
    tabix bcftools pymsaviz -y

conda activate variantopia

pip install cyvcf2
pip install setuptools
pip install ncls
```

This will obtain the Python packages and external programs as listed [on the main README page](https://github.com/zkstewart/variantopia?tab=readme-ov-file#prerequisites).

# Obtaining variantopia

Now that you have an environment ready to run variantopia, we need to obtain the software. You can do that by going to a location you'd like to store variantopia's code, then cloning the repository like:

```
git clone --recurse-submodules https://github.com/zkstewart/variantopia.git
```

As a collection of Python scripts, you do not need to compile the software.

Note that `--recurse-submodules` will obtain a version of the [SAIGE](https://github.com/saigegit/SAIGE) software as an embedded repository within variantopia. This can be left alone unless you want to use the `saige` mode of variantopia; if so, you will need to configure it [as detailed below](#saige)

# Validating variantopia installation

At this point, variantopia should be available to run. You can check this by requesting help information from each variantopia script. To begin, do the below:

```
cd variantopia
python variantopia.py -h
```

You should see a message which begins with:

`usage: variantopia.py [-h] [-v] {bayescan,msa,pangenome,plink,saige,vcf} ...`

# Installing prerequisites for GWAS (plink and saige modes)

The [plink](plink) and [saige](saige) modes, and the [vcf to plink](vcf#vcf-to-plink) mode, rely on further programs. These are only needed if you intend to use these modes.

## plink2 and R

The `plink` and `vcf to plink` modes call upon [plink2](https://www.cog-genomics.org/plink/2.0/), and plotting within the `plink` and `saige` modes calls upon R with the packages optparse, data.table and ggplot2 (and png, to re-make the plots as PDFs). These can be installed into your conda environment like:

```
conda install plink2 -y # bioconda
conda install r-base r-optparse r-data.table r-ggplot2 r-png -y # conda-forge
```

## SAIGE

variantopia pins a compatible SAIGE version as a git submodule at `external/SAIGE`, which is not downloaded by a plain clone. Obtain it by cloning with `--recurse-submodules` as [exampled above](#obtaining-variantopia). If you forgot to do this, and just obtained a plain clone of variantopia, you can fix this by entering the variantopia repository and running:

```
git submodule update --init external/SAIGE
```

Even if you have SAIGE installed elsewhere, to ensure compatibility with variantopia, you should setup the SAIGE that comes packaged with variantopia. This will let variantopia automatically find SAIGE without you needing to specify its location using command-line arguments such as `--saigeRscript` or `--saigeDir`.

To perform this installation, refer to the [pixi installation instructructions](https://saigegit.github.io/SAIGE-doc/docs/Installation_pixi.html) that are part of the SAIGE documentation. You should skip the first 'Download the SAIGE package from github' as you will be using the SAIGE package embedded within variantopia. The remaining steps from the installation of `pixi` through to the SAIGE package installation with `pixi run R CMD INSTALL .` will satisfy variantopia's requirements.

## annotarium

The optional gene annotation of `saige summarise` uses the GFF3 and annotable parsing of [annotarium](https://github.com/zkstewart/annotarium). Clone it somewhere convenient, and give its location to `saige summarise` with `--annotarium`:

```
git clone https://github.com/zkstewart/annotarium.git
```


# Anything else?

If you see some other message when asking for program help information, make an issue in this repository and I will give you some guidance on what might be going wrong.

Otherwise, you are now ready to use variantopia! Feel free to start on that immediately, or go to the [Using variantopia](https://github.com/zkstewart/variantopia/wiki/Using-variantopia) page if you need some guidance on how to do this.
