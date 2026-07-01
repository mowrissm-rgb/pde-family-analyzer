# PDE Family Analyzer

Finds fully-conserved (identical) residues across a Clustal Omega alignment of a
phosphodiesterase (PDE) family and highlights the ones that fall inside the
catalytic domain, exporting the result as a colored Excel report.

Part of a pharmacophore-modeling workflow: identifying which residues differ
between PDE subfamilies (and which are conserved) is the first step before
building family-specific pharmacophore models.

## How it works

1. Align all isoforms/orthologs of one PDE family with Clustal Omega (e.g. via
   the [EBI Clustal Omega tool](https://www.ebi.ac.uk/jdispatcher/msa/clustalo)),
   output in Clustal format (`.aln`).
2. Look up that family's catalytic domain boundaries on
   [UniProt](https://www.uniprot.org/) or [Pfam PF00233](https://www.ebi.ac.uk/interpro/entry/pfam/PF00233/)
   (PDEase_I domain), referenced against one specific sequence.
3. Run the analysis (web app or CLI, below) to get an Excel report listing every
   conserved residue, its position in each sequence, and the catalytic ones
   highlighted in pink.

## Web app (Streamlit)

```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Upload the `.aln` file, name the family, optionally enable catalytic-domain
highlighting with the boundaries from step 2 above, and download the report.

## Command line

```
pip install -r requirements.txt
python PDE_Batch_Analysis.py clustalo-PDE2.aln PDE2 --catalytic-start 580 --catalytic-end 830 --reference PDE2A_HUMAN
```

Omit `--catalytic-start`/`--catalytic-end` to get the conserved-residue table
without highlighting (rather than guessing at the wrong boundaries).

## Files

- `pde_analysis.py` — shared analysis logic (alignment parsing, conserved-residue
  extraction, Excel report generation)
- `streamlit_app.py` — web interface
- `PDE_Batch_Analysis.py` — command-line interface
