import io
import streamlit as st

from pde_analysis import extract_conserved_residues, build_workbook

st.set_page_config(page_title="PDE Family Analyzer", layout="wide")
st.title("PDE Family Analyzer")
st.write(
    "Upload a Clustal Omega alignment (.aln) for one PDE family. This finds every "
    "residue that's identical across all sequences and, if you give it the catalytic "
    "domain boundaries, highlights the ones that fall inside it."
)

uploaded_file = st.file_uploader("Clustal alignment file (.aln)", type=["aln", "txt", "clustal"])
pde_family = st.text_input("PDE family name", value="PDE2")

use_catalytic = st.checkbox(
    "Highlight catalytic domain",
    help="Leave this off if you haven't looked up this family's domain boundaries yet "
         "(UniProt / Pfam PF00233). Turning it on with the wrong numbers highlights the wrong residues.",
)

col1, col2 = st.columns(2)
with col1:
    catalytic_start = st.number_input("Catalytic domain start residue", min_value=0, value=0, step=1,
                                       disabled=not use_catalytic)
with col2:
    catalytic_end = st.number_input("Catalytic domain end residue", min_value=0, value=0, step=1,
                                     disabled=not use_catalytic)

if uploaded_file is not None:
    try:
        text = uploaded_file.getvalue().decode("utf-8")
        aln, conserved = extract_conserved_residues(io.StringIO(text))
    except Exception as e:
        st.error(f"Could not read alignment: {e}")
        aln, conserved = None, []

    if aln is not None:
        seq_names = [rec.id for rec in aln]
        st.success(f"{len(seq_names)} sequences loaded, {len(conserved)} conserved residues found.")
        reference_seq = st.selectbox("Reference sequence (defines catalytic residue numbering)", seq_names)

        if use_catalytic and catalytic_start > catalytic_end:
            st.error("Catalytic start must be <= catalytic end.")
        elif st.button("Generate report"):
            wb, info = build_workbook(
                aln, conserved, pde_family,
                catalytic_start=int(catalytic_start) if use_catalytic else None,
                catalytic_end=int(catalytic_end) if use_catalytic else None,
                reference_seq=reference_seq,
            )
            if wb is None:
                st.error(info)
            else:
                buffer = io.BytesIO()
                wb.save(buffer)
                buffer.seek(0)
                st.download_button(
                    "Download colored Excel report",
                    data=buffer,
                    file_name=f"PDE_{pde_family}_Conserved_Positions.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
                if info["highlight_catalytic"]:
                    st.info(
                        f"{info['catalytic_row_count']} conserved residues fall inside the "
                        f"catalytic domain ({info['reference_id']} {catalytic_start}-{catalytic_end})."
                    )
else:
    st.info("Upload a .aln file to get started.")
