import re
import csv
from PyPDF2 import PdfReader
from pathlib import Path
import pandas as pd

class PDFExtractor:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.text = ""
    
    def load_text(self):
        with open(self.pdf_path, "rb") as f:
            reader = PdfReader(f)
            self.text = ""
            for page in reader.pages:
                self.text += page.extract_text() + "\n"
        return self
    
    def extract_denied_transmittal(self, output_csv):
        
        # Read and clean text
        text = ""
        with open(self.pdf_path, "rb") as f:
            reader = PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += " " + page_text.replace("\n", " ")

        # Compress multiple spaces
        text = re.sub(r"\s+", " ", text)

        # --- Regex Pattern for claims data ---
        # Format: Hospital MM/DD/YYYY D MM/DD/YYYY MM/DD/YYYY PATIENT NAME. CATEGORY SERIES_NUMBER
        pattern = r"Hospital\s+(\d{2}/\d{2}/\d{4})\s+D\s+(\d{2}/\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})\s+([A-ZÁÉÍÓÚÑ ,.\-]+?\.)\s+([A-Z]{1,3})\s+(\d{12,})"

        matches = re.findall(pattern, text)

        if not matches:
            print("⚠️ No matches found. Check if the PDF format has changed.")
            return

        # --- Write results to CSV ---
        with open(output_csv, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["date_claim", "claim_no", "name_of_patient"])
            for match in matches:
                date_claim, discharge_date, admission_date, patient_name, category, series_number = match
                # Clean up patient name (remove trailing period if present)
                clean_name = patient_name.rstrip('.').strip()
                writer.writerow([date_claim.strip(), series_number.strip(), clean_name])

        print(f"✅ Extracted {len(matches)} records")
        print(f"📁 Saved to: {output_csv}")

    def extract_claim_info(self, output_csv):
        # Ensure output_csv is a string path
        output_csv = str(output_csv)
        
        # Create parent directory if it doesn't exist
        Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
        
        if not self.text:
            self.load_text()

        # Extract Name of Patient - appears after "Claim No. ::" followed by colons and the name
        patient_match = re.search(r'Claim No\. ::.*?:\s*\n\s*:\s*\n\s*:\s*([A-Z\s]+?)\n', self.text, re.DOTALL)

        # Claim No appears before "Name of Patient"
        claim_no_match = re.search(r'(\d{13})Name of Patient', self.text)
        
        # Member No/PIN is a P followed by 12 digits
        member_no_match = re.search(r'(P\d{12})', self.text)
        
        # Confinement Period appears as date to date format
        confinement_match = re.search(r'(\d{2}/\d{2}/\d{4})\s*to\s*(\d{2}/\d{2}/\d{4})', self.text)

        # Extracted values (or None if not found)
        patient_name = patient_match.group(1).strip() if patient_match else None
        claim_no = claim_no_match.group(1) if claim_no_match else None
        member_no = member_no_match.group(1) if member_no_match else None
        confinement_from = confinement_match.group(1) if confinement_match else None
        confinement_to = confinement_match.group(2) if confinement_match else None

        # Check if file exists to determine if we need headers
        file_exists = Path(output_csv).exists()
        
        # Prepare data for CSV
        csv_row = [patient_name, claim_no, member_no, confinement_from, confinement_to]
        
        with open(output_csv, 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header only if file doesn't exist
            if not file_exists:
                writer.writerow(["name_of_patient", "claim_no", "member_pin", "confinement_from", "confinement_to"])
            
            writer.writerow(csv_row)
        
        print(f"Claim info {'appended to' if file_exists else 'saved to'}: {output_csv}")

        return {
            "name_of_patient": patient_name,
            "claim_no": claim_no,
            "member_no_pin": member_no,
            "confinement_from": confinement_from,
            "confinement_to": confinement_to
        }
    