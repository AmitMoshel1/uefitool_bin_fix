import os 
import argparse
from pathlib import Path

FILE_PREFIX = "uefitool_bin_fix.py:"

PE_HEADER = b"\x4D\x5A" # Portable Executable
TE_HEADER = b"\x56\x5A" # Terse Executable

def verify_dir_or_file(target_path):
    try:
        return os.path.isdir(target_path)
    except Exception as e:
         print(f"[-] {FILE_PREFIX} verify_dir_or_file() - {e}!\n")

def get_mz_or_tz_offset(target_path):
    try:
        with open(target_path, "rb") as f:
            return f.read().find(PE_HEADER) or f.read().find(TE_HEADER)
    except Exception as e:
        print(f"[-] {FILE_PREFIX} get_mz_or_tz_offset() - {e}\n")

def get_file_size(target_path):
    try:
        if not target_path.is_file():
            print(f"{FILE_PREFIX} path given isn't to a file!")
            return -1
        return os.path.getsize(target_path)
    except Exception as e:
        print(f"[-] {FILE_PREFIX} get_file_size() - {e}\n")
        
def get_destination_path(target_path):
    try:
        destination_path = Path(target_path)
        return destination_path.with_name(f"{destination_path.stem}_fixed{destination_path.suffix}")
    except Exception as e:
        print(f"[-] {FILE_PREFIX} get_destination_path() - {e}\n")

def get_buffer_from_file(target_path):
    '''
        Returns the buffer from the 'MZ'/'TZ' header to the end of the binary
    '''
    try:
        with open(target_path, "rb") as f:
            header_index = get_mz_or_tz_offset(target_path)
            if not header_index:
                print(f"[-] {FILE_PREFIX} Couldn't find a MZ/TZ header for file\n")              
                return 0

            f.seek(header_index)
            return f.read() 

    except Exception as e:
            print(f"[-] {FILE_PREFIX} get_buffer_from_file() - {e}\n")

def write_buffer_to_file(buffer, destination_path):
    '''
        Receives the given buffer returned from get_buffer_from_file() function,
        and writes it to target_path
    '''
    try:
        with open(destination_path, "wb") as f:
            f.write(buffer)
        print(f"[+] {FILE_PREFIX} successfully written buffer to {destination_path}")
    except Exception as e:
        print(f"[-] {FILE_PREFIX} write_buffer_to_file() - {e}\n")
        
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-p",
        "--path",
         type=str,
         help=f"Input path to a directory or file to fix UEFITool extracted module\n")

    args = parser.parse_args()
    if not args.path:
        print(f"[-] {FILE_PREFIX} --path not specified!\n")
        return
    
    if(verify_dir_or_file(args.path)):
        for current_file in args.path.iterdir():
            if not current_file.is_file():
                print(f"[-] {FILE_PREFIX} Iterated file in directory isn't a file, Skipping!\n")
                continue
            
            header_index = get_mz_or_tz_offset(file)
            if not header_index:
                print(f"[-] {FILE_PREFIX} Couldn't find a MZ header for iterated file, Skipping!\n")              
                continue

            current_file = str(current_file).encode("ascii", "ignore").decode("ascii")

            bin_buffer = get_buffer_from_file(current_file)
            if not bin_buffer:
                print(f"{FILE_PREFIX} Failed getting buffer from source file, Skipping!\n")
                return

            destination_path = get_destination_path(current_file)
            write_buffer_to_file(bin_buffer, destination_path)
    else:
        current_file = str(args.path).encode("ascii", "ignore").decode("ascii")
        bin_buffer = get_buffer_from_file(current_file)
        destination_path = get_destination_path(current_file)
        write_buffer_to_file(bin_buffer, destination_path)

if __name__ == "__main__":
    main()

