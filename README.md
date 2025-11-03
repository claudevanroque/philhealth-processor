# PHILHEALTH Claims Processor

A comprehensive Python application for processing PHILHEALTH claims documents, extracting data, generating reports, and managing claim documentation for healthcare facilities.

## 🏥 About

This application is designed for **Cagayan de Oro Medical Center, Inc.** (Accreditation No: H10015452) to streamline the processing of PHILHEALTH claims documentation, including:

- Automated PDF data extraction from zipped claim files
- CSV data generation and merging
- Flexibility claims transmittal document generation
- Batch processing of multiple claim batches
- Document organization and archival

## 🚀 Features

### Core Functionality
- **Batch Processing**: Process multiple ZIP files containing PHILHEALTH claims
- **Password Protection**: Handle password-protected ZIP archives
- **PDF Data Extraction**: Extract claim information from PDF documents
- **CSV Generation**: Create structured data files from extracted information
- **Data Merging**: Combine claims and denied transmittal data
- **Sorting & Organization**: Sort claims chronologically by date
- **Report Generation**: Create professional flexibility claims transmittal PDFs

### Data Processing
- **Claims Processing**: Extract patient names, claim numbers, member PINs, confinement dates
- **Denied Claims**: Process denied claims transmittal documents
- **Data Validation**: Handle missing or invalid data gracefully
- **Date Formatting**: Convert dates to standardized M/D/Y format
- **Duplicate Handling**: Merge duplicate entries intelligently

### Output Generation
- **CSV Reports**: Detailed spreadsheet data for analysis
- **PDF Documents**: Professional transmittal documents
- **Merged Files**: Combined data from multiple sources
- **Organized Structure**: Systematic file organization

## 📁 Project Structure

```
PHILHEALTH/
├── main.py                     # Main processing script
├── requirements.txt            # Python dependencies
├── README.md                  # This documentation
├── dist/                      # Compiled executables
│   ├── PHILHEALTH_Processor.exe
│   └── PHILHEALTH_Processor_Debug.exe
├── helpers/                   # Core processing modules
│   ├── folder_reader.py       # Directory scanning
│   ├── zip_reader.py          # ZIP file processing
│   ├── extract_data_in_pdf.py # PDF data extraction
│   ├── document_processor.py  # Document generation
│   └── create_flexibility_claims.py # Report generation
├── philhealth/               # Input ZIP files directory
├── temp_pdf/                 # Temporary PDF processing (auto-deleted)
├── temp_csv/                 # Temporary CSV files (auto-deleted)
└── output/                   # Final output files
```

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- Windows Operating System (for Word document processing)
- Microsoft Word (for document generation features)

### Setup Instructions

1. **Clone or Download** the project to your local machine

2. **Install Python Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Installation**
   ```bash
   python main.py
   ```

### Alternative: Use Pre-built Executable
- Use `PHILHEALTH_Processor.exe` from the `dist/` folder
- No Python installation required
- Double-click to run or execute from command line

## 🔨 Building Executable

### Creating .exe with Environment Variables

If you need to build your own executable with custom configurations or environment variables, follow these steps:

#### 1. Install PyInstaller
```bash
pip install pyinstaller
```

#### 2. Create Environment File (.env)
Create a `.env` file in your project root with your configuration:
```env
ZIP_PASSWORD=your_zip_password_here
FACILITY_NAME=Cagayan de Oro Medical Center, Inc.
ACCREDITATION_NO=H10015452
FACILITY_ADDRESS=Tiano-Nacalaban Sts., Cagayan de Oro City
DEBUG_MODE=False
```

#### 3. Modify main.py to use .env (Optional)
Add environment variable support to your main.py:
```python
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

ZIP_PASSWORD = os.getenv('ZIP_PASSWORD')
```

#### 4. Build the Executable

**Basic Build:**
```bash
pyinstaller --onefile main.py --name PHILHEALTH_Processor
```

**Advanced Build with Options:**
```bash
pyinstaller --onefile --windowed --icon=icon.ico --add-data ".env;." --hidden-import=helpers.folder_reader --hidden-import=helpers.zip_reader --hidden-import=helpers.extract_data_in_pdf --hidden-import=helpers.document_processor --hidden-import=helpers.create_flexibility_claims main.py --name PHILHEALTH_Processor
```

**Debug Build:**
```bash
pyinstaller --onefile --console --debug=all main.py --name PHILHEALTH_Processor_Debug
```

#### 5. Build Options Explanation

| Option | Purpose |
|--------|---------|
| `--onefile` | Create a single executable file |
| `--windowed` | Hide console window (GUI mode) |
| `--console` | Show console window (for debugging) |
| `--icon=icon.ico` | Add custom icon to executable |
| `--add-data ".env;."` | Include .env file in executable |
| `--hidden-import` | Explicitly include helper modules |
| `--debug=all` | Enable all debug information |
| `--name` | Set executable name |

#### 6. Advanced PyInstaller Spec File

For more control, create a `.spec` file:

```bash
pyinstaller --onefile main.py --name PHILHEALTH_Processor
```

Then edit the generated `PHILHEALTH_Processor.spec` file:
```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('.env', '.'), ('MotionForConsiderationTemplate.docx', '.')],
    hiddenimports=[
        'helpers.folder_reader',
        'helpers.zip_reader', 
        'helpers.extract_data_in_pdf',
        'helpers.document_processor',
        'helpers.create_flexibility_claims'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PHILHEALTH_Processor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    cofile=None,
    icon='icon.ico'
)
```

Build using spec file:
```bash
pyinstaller PHILHEALTH_Processor.spec
```

#### 7. Environment Variables in Executable

When using environment variables in your executable:

**Option 1: Bundle .env file**
```bash
pyinstaller --onefile --add-data ".env;." main.py
```

**Option 2: System environment variables**
Set variables in Windows:
```cmd
set ZIP_PASSWORD=your_password
set FACILITY_NAME=Your Facility Name
PHILHEALTH_Processor.exe
```

**Option 3: Configuration file**
Create `config.ini` and bundle it:
```ini
[DEFAULT]
zip_password = your_password
facility_name = Your Facility Name
```

#### 8. Testing the Executable

1. **Test in clean environment** (different computer without Python)
2. **Verify all dependencies** are included
3. **Check file permissions** and Windows Defender exclusions
4. **Test with sample data** to ensure functionality
5. **Monitor performance** compared to Python script

#### 9. Troubleshooting Executable Build

**Common Issues:**

| Issue | Solution |
|-------|----------|
| Missing modules | Add `--hidden-import module_name` |
| Missing data files | Use `--add-data "source;dest"` |
| Large file size | Use `--exclude-module unused_module` |
| Slow startup | Consider `--onedir` instead of `--onefile` |
| Antivirus blocking | Add executable to antivirus exclusions |

**Size Optimization:**
```bash
# Exclude unnecessary modules
pyinstaller --onefile --exclude-module matplotlib --exclude-module scipy main.py
```

#### 10. Distribution

After building:
1. **Test executable** on target machines
2. **Create installer** using tools like NSIS or Inno Setup
3. **Digital signing** for enterprise distribution
4. **Version control** your .spec files
5. **Document dependencies** for users

## 📋 Usage

### Basic Usage

1. **Prepare Input Files**
   - Place PHILHEALTH ZIP files in the `philhealth/` directory
   - Ensure ZIP files are password-protected with the configured password

2. **Run the Processor**
   ```bash
   python main.py
   ```
   
   Or use the executable:
   ```bash
   .\dist\PHILHEALTH_Processor.exe
   ```

3. **Monitor Processing**
   - Watch console output for progress updates
   - Check for any error messages or warnings

4. **Review Output**
   - Check `output/` folder for final PDF documents
   - Review generated CSV files for data accuracy

### Advanced Configuration

#### ZIP Password Configuration
Update the password in `main.py`:
```python
ZIP_PASSWORD = "your_password_here"
```

#### Facility Information
Modify facility details in `helpers/create_flexibility_claims.py`:
```python
generator = FlexibilityClaimsPDFGenerator(
    facility_name="Your Facility Name",
    accreditation_no="Your Accreditation Number",
    address="Your Address"
)
```

## 📊 Input File Requirements

### ZIP File Structure
Each ZIP file should contain:
- **Claim PDFs**: Individual claim documents (filename not starting with 'H')
- **Transmittal PDFs**: Denied claims transmittal (filename starting with 'H')

### Expected PDF Content
- Patient names and claim numbers
- Member PIN numbers
- Confinement dates (admission/discharge)
- Claim filing dates

## 📄 Output Files

### Generated Files
For each processed ZIP file, the system generates:

1. **Individual Claim PDFs**: `temp_pdf/{zip_name}/{claim_number}(2).pdf`
2. **Claims CSV**: `temp_csv/{zip_name}_claims.csv`
3. **Denied CSV**: `temp_csv/{zip_name}_denied.csv`
4. **Merged CSV**: `temp_csv/{zip_name}_claims_merged.csv`
5. **Flexibility Claims PDF**: `temp_pdf/{zip_name}/{zip_name}flexibility_claims.pdf`
6. **Final Merged PDF**: `output/{zip_name}.pdf`

### CSV Data Structure
```csv
date_claim,name_of_patient,claim_no,member_pin,confinement_from,confinement_to
1/15/2025,John Doe,1234567890,PIN123456,1/10/2025,1/12/2025
```

## 🔧 Troubleshooting

### Common Issues

#### Missing Dependencies
```bash
pip install --upgrade -r requirements.txt
```

#### ZIP Password Errors
- Verify the ZIP_PASSWORD in main.py matches your files
- Ensure ZIP files are actually password-protected

#### PDF Processing Errors
- Check PDF file integrity
- Ensure PDFs contain extractable text (not scanned images)
- Verify PDF format compatibility

#### Memory Issues
- Process smaller batches of files
- Ensure sufficient disk space for temporary files

#### Microsoft Word Issues
- Ensure Microsoft Word is installed and properly licensed
- Run as administrator if COM object errors occur

### Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `KeyError: ['date_claim'] not in index` | Missing date column in CSV | Check PDF extraction logic |
| `Password required` | Incorrect ZIP password | Update ZIP_PASSWORD variable |
| `File not found` | Missing input files | Verify philhealth/ directory |
| `COM object error` | Word processing issue | Restart application, check Word installation |

## 🔒 Security Considerations

- **Password Storage**: ZIP passwords are stored in plain text in the code
- **Temporary Files**: Sensitive data is temporarily stored on disk
- **File Permissions**: Ensure proper file system permissions
- **Data Handling**: Follow healthcare data protection regulations

## 📈 Performance

### Processing Capacity
- **Small batches (10-50 claims)**: ~30 seconds
- **Medium batches (50-200 claims)**: ~2-5 minutes  
- **Large batches (200+ claims)**: ~5-15 minutes

### System Requirements
- **RAM**: Minimum 4GB, Recommended 8GB+
- **Storage**: 1GB free space per 100 claims
- **CPU**: Multi-core processor recommended

## 🔄 Maintenance

### Regular Tasks
1. **Clean temporary directories** if processing stops unexpectedly
2. **Update ZIP passwords** as needed
3. **Backup output files** regularly
4. **Monitor disk space** usage

### Updates and Modifications
- Modify facility information in helper files
- Update date formats in processing logic
- Adjust PDF template layouts as needed
- Update dependency versions periodically

## 📞 Support

### Getting Help
1. Check this README for common solutions
2. Review console output for specific error messages
3. Verify input file formats and structure
4. Test with smaller batches to isolate issues

### Development
- Python 3.8+ required for development
- Use virtual environment for dependency isolation
- Follow existing code structure for modifications
- Test thoroughly before deploying to production

## 📝 Version History

- **v1.0**: Initial release with basic processing
- **v1.1**: Added data merging and CSV generation
- **v1.2**: Improved date sorting and formatting
- **v1.3**: Enhanced error handling and flexibility claims
- **Current**: Stable production version with comprehensive features

## 🏥 Healthcare Compliance

This application is designed to assist with PHILHEALTH claims processing while maintaining:
- **Data accuracy** through automated extraction
- **Audit trails** via comprehensive logging
- **Standardized formats** for regulatory compliance
- **Secure processing** of sensitive healthcare data

---

*Developed for Cagayan de Oro Medical Center, Inc.*  
*Accreditation No: H10015452*  
*Tiano-Nacalaban Sts., Cagayan de Oro City*