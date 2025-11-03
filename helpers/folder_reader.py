from pathlib import Path

class FolderReader:
    def __init__(self, folder_path):
        # Initialize with the given folder path
        self.folder_path = Path(folder_path)
    
    def read(self):
        # Read folder contents - show only ZIP files.
        if not self.folder_path.exists():
            print(f"Folder not found: {self.folder_path}")
            return
        
        print(f"Reading ZIP files in: {self.folder_path}")
        
        zip_count = 0
        for item in self.folder_path.iterdir():
            if item.is_file() and item.name.lower().endswith('.zip'):
                print(f"� {item.name}")
                zip_count += 1
        
        if zip_count == 0:
            print("No ZIP files found in this folder.")
        else:
            print(f"\nFound {zip_count} ZIP file(s)")
    
    def get_files(self):
        # Get list of ZIP files only.
        if not self.folder_path.exists():
            return []
        
        return [item.name for item in self.folder_path.iterdir()]
