"""
Core analysis logic for the PDE Family Analyzer.
Shared by both the CLI tool (PDE_Batch_Analysis.py) and the Streamlit web app (streamlit_app.py).
"""

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
from Bio import AlignIO


def extract_conserved_residues(alignment_file):
    """Extract fully conserved (identical, non-gap) residues across all sequences.
    alignment_file can be a path or a file-like object (e.g. Streamlit's uploaded file)."""
    aln = AlignIO.read(alignment_file, "clustal")

    conserved = []
    for col_idx in range(aln.get_alignment_length()):
        residues = [str(record.seq[col_idx]) for record in aln]
        if len(set(residues)) == 1 and residues[0] != '-':
            conserved.append((col_idx, residues[0]))

    return aln, conserved


def compute_ungapped_position_map(seq_str):
    """Map each alignment column index -> 1-based ungapped residue position (None if it's a gap)"""
    positions = []
    counter = 0
    for char in seq_str:
        if char != '-':
            counter += 1
            positions.append(counter)
        else:
            positions.append(None)
    return positions


def get_ungapped_positions(aln, conserved_cols):
    """For every sequence, translate each conserved alignment column into that sequence's own residue number"""
    result = {}
    for record in aln:
        pos_map = compute_ungapped_position_map(str(record.seq))
        result[record.id] = [(pos_map[aln_pos], res) for aln_pos, res in conserved_cols]
    return result


def build_workbook(aln, conserved, pde_family, catalytic_start=None, catalytic_end=None, reference_seq=None):
    """Build the colored openpyxl Workbook. Returns (workbook, info_dict) or (None, error_message)."""
    seq_names = [rec.id for rec in aln]

    reference_id = reference_seq or seq_names[0]
    if reference_id not in seq_names:
        return None, f"Reference sequence '{reference_id}' not in alignment. Available: {seq_names}"

    highlight_catalytic = catalytic_start is not None and catalytic_end is not None
    ungapped = get_ungapped_positions(aln, conserved)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = pde_family

    headers = ['Conserved_Position_#']
    for name in seq_names:
        headers.extend([f'{name}_Pos', f'{name}_Res'])
    ws.append(headers)

    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    catalytic_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    catalytic_row_count = 0

    for idx, (aln_pos, res) in enumerate(conserved, 1):
        row_data = [idx]
        for name in seq_names:
            pos, r = ungapped[name][idx - 1]
            row_data.extend([pos, r])
        ws.append(row_data)

        if highlight_catalytic:
            ref_pos, _ = ungapped[reference_id][idx - 1]
            if catalytic_start <= ref_pos <= catalytic_end:
                catalytic_row_count += 1
                for col in range(1, len(row_data) + 1):
                    ws.cell(row=idx + 1, column=col).fill = catalytic_fill

    for col_idx, header in enumerate(headers, 1):
        col_letter = openpyxl.utils.get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = max(12, len(header) + 2)

    info = {
        "seq_names": seq_names,
        "num_conserved": len(conserved),
        "reference_id": reference_id,
        "highlight_catalytic": highlight_catalytic,
        "catalytic_row_count": catalytic_row_count,
    }
    return wb, info
