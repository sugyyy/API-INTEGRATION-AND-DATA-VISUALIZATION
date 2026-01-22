import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
from io import BytesIO
import os
import tempfile

## Streamlit app UI
st.set_page_config(
    page_title="CSV Analyzer & Report Generator",
    page_icon="📊",
    layout="wide",
)


st.title("📊 CSV Analyzer with Graphs & PDF Export")

# Upload
uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])

# PDF Generator
class PDFReport(FPDF):
    def header(self):
        self.set_font("Arial", "B", 14)
        self.cell(0, 10, "CSV Data Analysis Report", ln=1, align='C')
        self.ln(5)

    def add_section_title(self, title):
        self.set_font("Arial", "B", 12)
        self.cell(0, 10, title, ln=1)
        self.ln(2)

    def add_table(self, df):
        self.set_font("Arial", size=6)
        epw = self.w - 2 * self.l_margin  # Effective page width
        col_width = epw / len(df.columns)  # Equal width per column

        # Header
        for col in df.columns:
            self.cell(col_width, 8, str(col), border=1, align='C')
        self.ln()

        # Rows
        for _, row in df.iterrows():
            for item in row:
                text = str(round(item, 2)) if isinstance(item, (int, float)) else str(item)
                self.cell(col_width, 8, text, border=1, align='C')
            self.ln()


        # Rows
        for _, row in df.iterrows():
            for item in row:
                text = str(round(item, 2)) if isinstance(item, (int, float)) else str(item)
                self.cell(col_width, 8, text, border=1, align='C')
            self.ln()


# Main
if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.subheader("📄 Data Preview")
    st.dataframe(df)

    numeric_cols = df.select_dtypes(include='number')
    cat_cols = df.select_dtypes(include='object')

    if not numeric_cols.empty:
        st.subheader("📈 Numeric Column Statistics")
        stats_numeric = numeric_cols.describe().T
        stats_numeric['missing'] = numeric_cols.isnull().sum()
        stats_numeric['zero_count'] = (numeric_cols == 0).sum()
        st.dataframe(stats_numeric)

        st.subheader("📊 Histograms")
        for col in numeric_cols.columns:
            fig, ax = plt.subplots()
            numeric_cols[col].hist(ax=ax, bins=20, color='skyblue', edgecolor='black')
            ax.set_title(f'Histogram: {col}')
            ax.set_xlabel(col)
            ax.set_ylabel("Frequency")
            st.pyplot(fig)

        st.subheader("📉 Boxplots")
        for col in numeric_cols.columns:
            fig, ax = plt.subplots()
            ax.boxplot(numeric_cols[col].dropna(), vert=False)
            ax.set_title(f'Boxplot: {col}')
            ax.set_xlabel(col)
            st.pyplot(fig)

    if not cat_cols.empty:
        st.subheader("🏷️ Categorical Column Summary")
        cat_analysis = pd.DataFrame({
            "Unique Values": cat_cols.nunique(),
            "Most Frequent": cat_cols.mode().iloc[0],
            "Frequency": cat_cols.apply(lambda x: x.value_counts().iloc[0]),
            "Missing": cat_cols.isnull().sum()
        })
        st.dataframe(cat_analysis)

    st.subheader("📥 Generate PDF Report (Only Stats)")
else:
    st.title("Upload the file ",anchor=False)
    
    
    # Inside: if st.button("Generate PDF Report"):
if st.button("Generate PDF Report"):
    pdf = PDFReport(orientation='L')  # Landscape mode
    pdf.add_page()

    # Add Numeric Stats
    if not numeric_cols.empty:
        pdf.add_section_title("Numeric Column Analysis")
        pdf.add_table(stats_numeric.reset_index().rename(columns={"index": "Column"}))

        # Add Histograms
        pdf.add_section_title("Histograms")
        for col in numeric_cols.columns:
            fig, ax = plt.subplots()
            numeric_cols[col].hist(ax=ax, bins=20, color='skyblue', edgecolor='black')
            ax.set_title(f'Histogram: {col}')
            ax.set_xlabel(col)
            ax.set_ylabel("Frequency")

            tmpfile = BytesIO()
            fig.savefig(tmpfile, format='png')
            tmpfile.seek(0)
            tmp_path = os.path.join(tempfile.gettempdir(), f"{col}_hist.png")
            with open(tmp_path, "wb") as f:
                f.write(tmpfile.read())
            pdf.image(tmp_path, w=180)
            plt.close(fig)

        # Add Boxplots
        pdf.add_section_title("Boxplots")
        for col in numeric_cols.columns:
            fig, ax = plt.subplots()
            ax.boxplot(numeric_cols[col].dropna(), vert=False)
            ax.set_title(f'Boxplot: {col}')
            ax.set_xlabel(col)

            tmpfile = BytesIO()
            fig.savefig(tmpfile, format='png')
            tmpfile.seek(0)
            tmp_path = os.path.join(tempfile.gettempdir(), f"{col}_box.png")
            with open(tmp_path, "wb") as f:
                f.write(tmpfile.read())
            pdf.image(tmp_path, w=180)
            plt.close(fig)

    
    
    
    # Add Categorical Stats
    if not cat_cols.empty:
        pdf.add_section_title("Categorical Column Analysis")
        pdf.add_table(cat_analysis.reset_index().rename(columns={"index": "Column"}))

    # Export PDF to buffer
    pdf_buffer = BytesIO()
    pdf_bytes = pdf.output(dest='S').encode('latin1')  # Required for proper binary encoding
    pdf_buffer.write(pdf_bytes)
    pdf_buffer.seek(0)

    st.success("✅ PDF report with graphs generated!")
    st.download_button("📄 Download PDF", data=pdf_buffer, file_name="report_with_graphs.pdf", mime="application/pdf")

else:
    st.info("⬆️ Upload a CSV file to begin.")
