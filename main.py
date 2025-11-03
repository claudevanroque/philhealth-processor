from pathlib import Path
from helpers.folder_reader import FolderReader
from helpers.zip_reader import ZipReader
from helpers.extract_data_in_pdf import PDFExtractor
from helpers.document_processor import PhilHealthDocumentProcessor
from helpers.create_flexibility_claims import generate_flexibility_claims_from_csv
import tempfile
import shutil
from PyPDF2 import PdfMerger
import os
from dotenv import load_dotenv
load_dotenv()

def read_folder_contents(folder_path):
    reader = FolderReader(folder_path)
    return reader.get_files()

def read_zip_contents(zip_path, temp_directory, password=None):
    reader = ZipReader(zip_path, password)
    return reader.get_files(temp_directory)

def extract_pdf_data(pdf_path, temp_csv_folder):
    extractor = PDFExtractor(pdf_path)
    return extractor.extract_claim_info(temp_csv_folder)

def extract_pdf_denied_transmittal(pdf_path, temp_csv_folder):
    extractor = PDFExtractor(pdf_path)
    return extractor.extract_denied_transmittal(temp_csv_folder)

def process_pdfs(output_pdf, patient_name, claim_no):
    processor = PhilHealthDocumentProcessor(output_pdf=output_pdf)
    try:
        processor.generate_pdf(patient_name, claim_no)
    finally:
        processor.cleanup_word_app()

def merge_pdfs_in_temp_folder(temp_folder_path, output_filename="merged_pdfs.pdf"):
    
    merger = PdfMerger()
    pdf_files = []
    
    # Get all PDF files in temp folder
    for file in os.listdir(temp_folder_path):
        if file.lower().endswith('.pdf'):
            pdf_files.append(os.path.join(temp_folder_path, file))
    
    # Sort files for consistent ordering
    pdf_files.sort()
    
    # Merge PDFs
    for pdf_file in pdf_files:
        merger.append(pdf_file)
    
    # Write merged PDF to the specified output path
    with open(output_filename, 'wb') as output_file:
        merger.write(output_file)
    
    merger.close()
    return output_filename

def merge_csv_files(claims_csv_path, denied_csv_path, output_csv_path=None):
    import pandas as pd
    
    # Read the CSV files
    claims_df = pd.read_csv(claims_csv_path)
    denied_df = pd.read_csv(denied_csv_path)
    
    # Merge on claim_no, keeping all records from claims_df and adding date_claim where available
    merged_df = pd.merge(claims_df, denied_df[['claim_no', 'date_claim']], on='claim_no', how='left')
    
    # Reorder columns to put date_claim first
    cols = ['date_claim'] + [col for col in merged_df.columns if col != 'date_claim']
    merged_df = merged_df[cols]
    
    # Sort by date_claim in ascending order
    merged_df = merged_df.sort_values('claim_no', ascending=True).reset_index(drop=True)
    
    # Determine output path if not provided
    if output_csv_path is None:
        claims_path = Path(claims_csv_path)
        output_csv_path = claims_path.parent / f"{claims_path.stem}_merged{claims_path.suffix}"
    
    # Save the merged result
    merged_df.to_csv(output_csv_path, index=False)
    
    print(f"Merged CSV saved to: {output_csv_path}")
    print(f"Shape: {merged_df.shape}")
    print(f"Columns: {merged_df.columns.tolist()}")
    
    return str(output_csv_path)

def process():
    print("Starting PHILHEALTH processing...")
    
    # ZIP password (same for all files - replace with your actual password)
    ZIP_PASSWORD = os.getenv("ZIP_PASSWORD")
    
    temp_dir = tempfile.mkdtemp()
    # temp_dir2 = tempfile.mkdtemp()
    # Use current working directory instead of __file__ path for executable compatibility
    base_folder = Path.cwd()
    print(f"Base folder: {base_folder}")
    temp_folder = base_folder / "temp_pdf"
    temp_folder.mkdir(exist_ok=True)
    output_folder = base_folder / "output"
    output_folder.mkdir(exist_ok=True)
    temp_csv_folder = base_folder / "temp_csv"
    temp_csv_folder.mkdir(exist_ok=True)
    folder_path = base_folder / "philhealth"
    print(f"Looking for files in: {folder_path}")
    zip_files = read_folder_contents(folder_path)
    print(f"Found zip files: {zip_files}")
    for zip_file in zip_files:
        zip_path = folder_path / zip_file
        files_in_zip = read_zip_contents(zip_path, temp_dir, ZIP_PASSWORD)
        zip_folder = temp_folder / zip_file.replace('.zip', '')
        zip_folder.mkdir(exist_ok=True)
        for pdf_path in files_in_zip:
            pdf_file_name = pdf_path.split('\\')[-1]
            if pdf_file_name[0] != 'H':
                data = extract_pdf_data(pdf_path, temp_csv_folder / f"{zip_file.replace('.zip', '')}_claims.csv")
                shutil.copy2(pdf_path, zip_folder)
                pdf_name = pdf_file_name.split('.')[0]
                temp_pdf_file_name = f"{zip_folder}/{pdf_name}(2).pdf"
                process_pdfs(temp_pdf_file_name, data.get("name_of_patient"), data.get("claim_no"))
            else:
                shutil.copy2(pdf_path, zip_folder)
                extract_pdf_denied_transmittal(pdf_path, temp_csv_folder / f"{zip_file.replace('.zip', '')}_denied.csv")
        output_file_name = zip_file.replace('.zip', '.pdf')
        
        # Merge CSV files for this zip file
        claims_csv = temp_csv_folder / f"{zip_file.replace('.zip', '')}_claims.csv"
        denied_csv = temp_csv_folder / f"{zip_file.replace('.zip', '')}_denied.csv"

        if claims_csv.exists() and denied_csv.exists():
            merged_csv_path = merge_csv_files(claims_csv, denied_csv)
            print(f"Merged data available at: {merged_csv_path}")
            
            # Generate flexibility claims PDF from merged data
            pdf_filename = f"{zip_file.replace('.zip', '')}flexibility_claims.pdf"
            pdf_output_path = zip_folder / pdf_filename
            generate_flexibility_claims_from_csv(merged_csv_path, str(pdf_output_path))
            print(f"Flexibility claims PDF: {pdf_output_path}")
            
        elif claims_csv.exists():
            print(f"Only claims CSV found for {zip_file}")
        elif denied_csv.exists():
            print(f"Only denied CSV found for {zip_file}")
        
        merge_pdfs_in_temp_folder(zip_folder, output_folder / output_file_name)

    shutil.rmtree(temp_dir)        
    shutil.rmtree(temp_folder)
    shutil.rmtree(temp_csv_folder)

if __name__ == "__main__":
    process()