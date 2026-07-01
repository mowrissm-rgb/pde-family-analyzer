#!/usr/bin/env python3
"""
Batch PDE Family Analysis Tool (CLI)
Converts raw ClustalO alignments -> Colored Excel reports with conserved residues
"""

import sys
import argparse

from pde_analysis import extract_conserved_residues, build_workbook


def parse_args():
    parser = argparse.ArgumentParser(
        description="Batch PDE Family Analysis Tool: alignment -> colored conserved-residue Excel report",
        epilog=(
            "Steps: 1) reads a ClustalO alignment, 2) finds residues identical across "
            "every sequence, 3) writes them to Excel, 4) highlights the catalytic domain "
            "if you supply its boundaries."
        ),
    )
    parser.add_argument("alignment_file", help="Path to Clustal-format alignment file (.aln)")
    parser.add_argument("pde_family", help="PDE family name, e.g. PDE2")
    parser.add_argument("--catalytic-start", type=int, default=None,
                         help="Start residue (numbered per --reference sequence) of the catalytic domain")
    parser.add_argument("--catalytic-end", type=int, default=None,
                         help="End residue (numbered per --reference sequence) of the catalytic domain")
    parser.add_argument("--reference", default=None,
                         help="Sequence ID whose numbering defines the catalytic region (default: first sequence in file)")
    parser.add_argument("--output", default=None,
                         help="Output .xlsx path (default: PDE_<family>_Conserved_Positions.xlsx)")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    if (args.catalytic_start is None) != (args.catalytic_end is None):
        print("Error: provide both --catalytic-start and --catalytic-end, or neither.")
        sys.exit(1)
    if args.catalytic_start is not None and args.catalytic_start > args.catalytic_end:
        print("Error: --catalytic-start must be <= --catalytic-end.")
        sys.exit(1)

    output_file = args.output or f"PDE_{args.pde_family}_Conserved_Positions.xlsx"

    try:
        aln, conserved = extract_conserved_residues(args.alignment_file)
    except Exception as e:
        print(f"Error reading alignment: {e}")
        sys.exit(1)

    print(f"Processing {args.pde_family}: {len(list(aln))} sequences")
    print(f"Found {len(conserved)} conserved residues")

    if args.catalytic_start is None:
        print("No --catalytic-start/--catalytic-end given — skipping catalytic highlight "
              "(look up the domain range for this family on UniProt/Pfam PF00233 first).")

    wb, info = build_workbook(
        aln, conserved, args.pde_family,
        catalytic_start=args.catalytic_start,
        catalytic_end=args.catalytic_end,
        reference_seq=args.reference,
    )
    if wb is None:
        print(f"Error: {info}")
        sys.exit(1)

    wb.save(output_file)
    print(f"Saved: {output_file}")
    if info["highlight_catalytic"]:
        print(f"  Catalytic region ({info['reference_id']} positions "
              f"{args.catalytic_start}-{args.catalytic_end}) highlighted in pink/red "
              f"({info['catalytic_row_count']} residues)")
