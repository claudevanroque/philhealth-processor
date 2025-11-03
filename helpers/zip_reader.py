import zipfile
from pathlib import Path
try:
    import pyzipper
    HAS_PYZIPPER = True
except ImportError:
    HAS_PYZIPPER = False

class ZipReader:
    def __init__(self, zip_path, password=None):
        # Initialize with ZIP file path and optional password.
        self.zip_path = zip_path
        self.password = password.encode() if password else None
    
    def _try_pyzipper(self, operation_func):
        # Try using pyzipper for AES-encrypted ZIP files.
        if not HAS_PYZIPPER or not self.password:
            return None
        
        try:
            with pyzipper.AESZipFile(self.zip_path, 'r') as zip_file:
                zip_file.setpassword(self.password)
                return operation_func(zip_file)
        except Exception:
            return None
    
    def _try_zipfile(self, operation_func):
        # Try using standard zipfile.
        try:
            with zipfile.ZipFile(self.zip_path, 'r') as zip_file:
                # Test if we can read the file list
                try:
                    file_list = zip_file.namelist()
                except RuntimeError as e:
                    if self.password and "password" in str(e).lower():
                        zip_file.setpassword(self.password)
                        file_list = zip_file.namelist()
                    else:
                        raise e
                return operation_func(zip_file, file_list)
        except Exception:
            return None
    
    def read(self):
        # Read ZIP contents.
        def operation_pyzipper(zip_file):
            print(f"Reading: {self.zip_path} (using AES)")
            for item in zip_file.namelist():
                if item.endswith('/'):
                    print(f"📁 {item}")
                else:
                    print(f"📄 {item}")
            return True
        
        def operation_zipfile(zip_file, file_list):
            print(f"Reading: {self.zip_path} (using standard)")
            for item in file_list:
                if item.endswith('/'):
                    print(f"📁 {item}")
                else:
                    print(f"📄 {item}")
            return True
        
        # Try pyzipper first for AES encryption
        result = self._try_pyzipper(operation_pyzipper)
        if result is not None:
            return
        
        # Fall back to standard zipfile
        result = self._try_zipfile(operation_zipfile)
        if result is None:
            print(f"Error reading ZIP: {self.zip_path}")
    
    def get_files(self, temp_directory=None):
        # Get list of files in ZIP.
        def operation_pyzipper(zip_file):
            files = [item for item in zip_file.namelist() if not item.endswith('/')]
            if temp_directory:
                zip_file.extractall(temp_directory)
                return [str(Path(temp_directory) / item) for item in files]
            return files
        
        def operation_zipfile(zip_file, file_list):
            files = [item for item in file_list if not item.endswith('/')]
            if temp_directory:
                if self.password:
                    zip_file.extractall(temp_directory, pwd=self.password)
                else:
                    zip_file.extractall(temp_directory)
                return [str(Path(temp_directory) / item) for item in files]
            return files
        
        # Try pyzipper first for AES encryption
        result = self._try_pyzipper(operation_pyzipper)
        if result is not None:
            return result
        
        # Fall back to standard zipfile
        result = self._try_zipfile(operation_zipfile)
        if result is None:
            print(f"Error reading ZIP: {self.zip_path}")
            return []
        
        return result
    
    def extract_all(self, extract_path="."):
        # Extract all files.
        def operation_pyzipper(zip_file):
            zip_file.extractall(extract_path)
            print(f"Extracted to: {extract_path} (using AES)")
            return True
        
        def operation_zipfile(zip_file, file_list):
            if self.password:
                zip_file.extractall(extract_path, pwd=self.password)
            else:
                zip_file.extractall(extract_path)
            print(f"Extracted to: {extract_path} (using standard)")
            return True
        
        # Try pyzipper first for AES encryption
        result = self._try_pyzipper(operation_pyzipper)
        if result is not None:
            return result
        
        # Fall back to standard zipfile
        result = self._try_zipfile(operation_zipfile)
        if result is None:
            print(f"Error extracting: {self.zip_path}")
            return False
        
        return result
