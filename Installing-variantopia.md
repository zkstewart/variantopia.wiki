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

Now, run the below command to set up a new environment for running variantopia.

```
conda create -n variantopia python -y
conda activate variantopia
```

For now, we just want a blank environment containing Python. We will build on this shortly.

# Validating Python installation

At this point you should have a working Python installation. In your command terminal, if you enter:

`python --version`

You should see some message akin to:

`Python 3.X.X`

You should make sure your Python version is `3.11` or higher, as variantopia has not been validated to be compatible with older versions.

# Installing Python prerequisites

The next step is to install the Python packages as listed [on the main README page](https://github.com/zkstewart/variantopia?tab=readme-ov-file#prerequisites). The below command should do this all automatically.

```
conda install biopython numpy pandas matplotlib plotly -y # conda-forge
conda install tabix bcftools -y # bioconda
pip install cyvcf2
pip install setuptools
pip install ncls
```

# Obtaining variantopia

Now that you have an environment ready to run variantopia, we need to obtain the software. You can do that by going to a location you'd like to store variantopia's code, then cloning the repository like:

```
git clone https://github.com/zkstewart/variantopia.git
```

As a collection of Python scripts, you do not need to compile the software.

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

The `plink` and `vcf to plink` modes call upon [plink2](https://www.cog-genomics.org/plink/2.0/), and plotting within the `plink` and `saige` modes calls upon R with the packages optparse, data.table and ggplot2. These can be installed into your conda environment like:

```
conda install plink2 -y # bioconda
conda install r-base r-optparse r-data.table r-ggplot2 -y # conda-forge
```

If you would prefer to keep these in separate environments, you can instead give their locations to variantopia with `--plink2` and `--rscript`.

## SAIGE

The `saige` modes run [SAIGE](https://github.com/saigegit/SAIGE); if you use them, please cite SAIGE. variantopia pins a compatible SAIGE version as a git submodule at `external/SAIGE`, which is not downloaded by a plain clone. Obtain it by cloning with `--recurse-submodules`:

```
git clone --recurse-submodules https://github.com/zkstewart/variantopia.git
```

or within an existing clone:

```
cd variantopia
git submodule update --init external/SAIGE
```

The SAIGE R package must also be installed, at the same version as the submodule. SAIGE provides a [pixi](https://pixi.sh/) environment for this (see its `pixi.toml` and `docker/Dockerfile`). If that environment is built within `external/SAIGE`, variantopia finds its Rscript automatically. Otherwise, specify an Rscript with SAIGE installed using `--saigeRscript`, or another SAIGE checkout using `--saigeDir`. variantopia checks that the installed SAIGE package version matches the SAIGE scripts it runs.

## annotarium

The optional gene annotation of `saige summarise` uses the GFF3 and annotable parsing of [annotarium](https://github.com/zkstewart/annotarium). Clone it somewhere convenient, and give its location to `saige summarise` with `--annotarium`:

```
git clone https://github.com/zkstewart/annotarium.git
```


# Anything else?

If you see some other message when asking for program help information, make an issue in this repository and I will give you some guidance on what might be going wrong.

Otherwise, you are now ready to use variantopia! Feel free to start on that immediately, or go to the [Using variantopia](https://github.com/zkstewart/variantopia/wiki/Using-variantopia) page if you need some guidance on how to do this.
