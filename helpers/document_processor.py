# --------------------------------------------------------------
#  PhilHealthDocumentProcessor - CLASS-BASED ULTRA-FAST PDF GENERATOR
# --------------------------------------------------------------
import os
import tempfile
from datetime import datetime
from docx import Document
from pathlib import Path

class PhilHealthDocumentProcessor:
    # Class variable for Word application reuse
    _word_app = None

    def __init__(self, template_path=None, output_pdf=None):
        # Use current working directory for executable compatibility
        base_folder = Path.cwd()

        self.template_path = template_path or base_folder / "MotionForConsiderationTemplate.docx"
        self.output_pdf = output_pdf or base_folder / "Filled_MotionForConsideration.pdf"

        # Default replacements
        self.replacements = {
            "{{Date Now}}": datetime.now().strftime("%B %d, %Y"),
            "{{Name of Patient}}": "JUAN DELA CRUZ",
            "{{File Name/ Claim No.}}": "RTH-2025-001234"
        }

    @classmethod
    def cleanup_word_app(cls):
        """Clean up the global Word application instance."""
        try:
            if cls._word_app is not None:
                cls._word_app.Quit()
                cls._word_app = None
        except:
            pass

    def update_replacements(self, patient_name=None, claim_number=None, date=None):
        # Update replacement values dynamically.
        if patient_name:
            self.replacements["{{Name of Patient}}"] = patient_name.upper()
        if claim_number:
            self.replacements["{{File Name/ Claim No.}}"] = claim_number.upper()
        if date:
            self.replacements["{{Date Now}}"] = date
        else:
            self.replacements["{{Date Now}}"] = datetime.now().strftime("%B %d, %Y")

    def replace_placeholders_simple(self, doc):
        # Simple but robust placeholder replacement that handles spanning runs.
        for placeholder, replacement in self.replacements.items():
            # Replace in all paragraphs
            for para in doc.paragraphs:
                self._replace_in_paragraph(para, placeholder, replacement)

            # Replace in all tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        for para in cell.paragraphs:
                            self._replace_in_paragraph(para, placeholder, replacement)

            # Replace in headers and footers
            for section in doc.sections:
                for para in section.header.paragraphs:
                    self._replace_in_paragraph(para, placeholder, replacement)
                for para in section.footer.paragraphs:
                    self._replace_in_paragraph(para, placeholder, replacement)

    def _replace_in_paragraph(self, para, placeholder, replacement):
        # Check if placeholder exists in paragraph
        if placeholder not in para.text:
            return

        # Find all occurrences of the placeholder in the paragraph
        para_text = para.text
        start_pos = 0

        while placeholder in para_text[start_pos:]:
            idx = para_text.find(placeholder, start_pos)
            if idx == -1:
                break

            # Find which runs contain this occurrence
            current_pos = 0
            placeholder_runs = []

            for run in para.runs:
                run_start = current_pos
                run_end = current_pos + len(run.text)

                # Check if this run overlaps with the placeholder
                if run_end > idx and run_start < idx + len(placeholder):
                    placeholder_runs.append((run, run_start, run_end))

                current_pos = run_end

            if placeholder_runs:
                # Replace the placeholder across the runs
                first_run, run_start, run_end = placeholder_runs[0]
                last_run, last_run_start, last_run_end = placeholder_runs[-1]

                if len(placeholder_runs) == 1:
                    # Single run - simple replacement
                    run = first_run
                    local_start = idx - run_start
                    local_end = local_start + len(placeholder)
                    run.text = run.text[:local_start] + replacement + run.text[local_end:]
                    run.font.color.rgb = None
                else:
                    # Multiple runs - need to merge and replace
                    # Collect all text from placeholder runs
                    placeholder_text = ''.join(run.text for run, _, _ in placeholder_runs)

                    # Find the position within the combined text
                    local_start = idx - placeholder_runs[0][1]
                    local_end = local_start + len(placeholder)

                    # Create new text
                    new_text = placeholder_text[:local_start] + replacement + placeholder_text[local_end:]

                    # Replace the first run with the new text
                    first_run.text = new_text
                    first_run.font.color.rgb = None

                    # Remove the other runs that were part of the placeholder
                    runs_to_remove = []
                    for run, _, _ in placeholder_runs[1:]:
                        runs_to_remove.append(run._r)

                    for run_element in runs_to_remove:
                        run_element.getparent().remove(run_element)

            start_pos = idx + len(replacement)

    def convert_docx_to_pdf_fast(self, docx_path, pdf_path):
        import time

        # Method 1: Try pandoc first (fastest)
        try:
            start_time = time.time()
            import pypandoc
            pypandoc.convert_file(str(docx_path), 'pdf', outputfile=str(pdf_path))
            elapsed = time.time() - start_time
            if elapsed < 1.0:
                print(".3f")
                return True
        except Exception:
            pass

        # Method 2: Ultra-optimized Office automation with reuse
        try:
            import win32com.client

            # Reuse Word application if available
            if self._word_app is None:
                self._word_app = win32com.client.Dispatch("Word.Application")
                self._word_app.Visible = False
                self._word_app.DisplayAlerts = False
                self._word_app.ScreenUpdating = False

            # Open with maximum optimizations
            doc = self._word_app.Documents.Open(
                str(docx_path),
                ReadOnly=True,
                AddToRecentFiles=False,
                Visible=False,
                OpenAndRepair=False,
                NoEncodingDialog=True
            )

            # Save as PDF with minimal options
            doc.SaveAs2(
                str(pdf_path),
                FileFormat=17,  # wdFormatPDF
                CompatibilityMode=15  # wdCurrent
            )

            doc.Close(SaveChanges=False)
            return True
        except Exception as e:
            print(f"Office failed: {e}")
            pass

        # Method 3: Last resort
        try:
            from docx2pdf import convert
            convert(str(docx_path), str(pdf_path))
            return True
        except Exception:
            return False

    def generate_pdf(self, patient_name=None, claim_number=None):
        """Generate PDF with optional parameter updates."""
        # Update replacements if provided
        self.update_replacements(patient_name, claim_number)

        # Check template exists
        if not os.path.exists(self.template_path):
            print(f"Template not found: {self.template_path}")
            return False

        print("Processing document...")
        start_time = datetime.now()

        # Load and process document
        doc = Document(self.template_path)

        # Force all text to black
        for para in doc.paragraphs:
            for run in para.runs:
                run.font.color.rgb = None

        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        for run in para.runs:
                            run.font.color.rgb = None

        for section in doc.sections:
            for para in section.header.paragraphs:
                for run in para.runs:
                    run.font.color.rgb = None
            for para in section.footer.paragraphs:
                for run in para.runs:
                    run.font.color.rgb = None

        # Apply replacements
        self.replace_placeholders_simple(doc)

        # Save to temporary DOCX and convert to PDF
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as temp_docx:
            temp_docx_path = temp_docx.name
            doc.save(temp_docx_path)

        # Convert to PDF using fast method
        success = self.convert_docx_to_pdf_fast(temp_docx_path, self.output_pdf)

        # Clean up temporary file
        try:
            os.unlink(temp_docx_path)
        except:
            pass

        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        if success:
            print(".3f")
            print(f"PDF generated successfully: {self.output_pdf}")
            return True
        else:
            print("Failed to generate PDF")
            return False

# ---------- EASY API FUNCTION ----------
def generate_motion_pdf(patient_name="JUAN DELA CRUZ", claim_number="RTH-2025-001234", output_path=None):

    processor = PhilHealthDocumentProcessor(output_pdf=output_path)
    try:
        return processor.generate_pdf(patient_name, claim_number)
    finally:
        PhilHealthDocumentProcessor.cleanup_word_app()

# ---------- SCRIPT ----------
def main():
    base_folder = Path.cwd()
    output_path = base_folder / "output"
    os.makedirs(output_path, exist_ok=True)
    processor = PhilHealthDocumentProcessor(output_pdf=output_path / "MotionForConsiderationFor-1906271501764.pdf")
    processor.generate_pdf()

if __name__ == "__main__":
    try:
        main()
    finally:
        PhilHealthDocumentProcessor.cleanup_word_app()