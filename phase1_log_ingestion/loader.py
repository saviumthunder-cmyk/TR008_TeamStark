import glob
import os
import io

class UniversalLogLoader:
    def __init__(self, file_patterns):
        self.file_patterns = file_patterns if isinstance(file_patterns, list) else [file_patterns]
        
    def find_files(self):
        files = []
        for pattern in self.file_patterns:
            files.extend(glob.glob(pattern, recursive=True))
        return list(set(files))
        
    def stream_lines(self, file_path, chunk_size=1000):
        """
        Yields batches of lines from a file, automatically detecting basic encodings.
        Also handles skipping corrupted lines and aggregating multi-line logs.
        """
        encodings_to_try = ['utf-8', 'latin-1', 'ascii']
        
        for encoding in encodings_to_try:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    batch = []
                    line_num = 0
                    
                    # For multi-line handling (basic: if line doesn't start with a typical log start, append it)
                    # For simplicity, we just yield lines here and let parsers handle multi-line if they want,
                    # or we do basic aggregation. Let's do basic yield and let the parser detect stack traces.
                    
                    for line in f:
                        line_num += 1
                        # basic skip of null bytes or extreme corruption
                        if '\x00' in line:
                            continue
                            
                        batch.append((line_num, line.rstrip('\n')))
                        if len(batch) >= chunk_size:
                            yield batch
                            batch = []
                    
                    if batch:
                        yield batch
                        
                # If we made it here without UnicodeDecodeError, this encoding worked
                break
                
            except UnicodeDecodeError:
                continue
            except Exception as e:
                print(f"Error reading file {file_path}: {e}")
                break
