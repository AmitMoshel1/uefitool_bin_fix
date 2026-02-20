import os 
import argparse
from pathlib import Path

FILE_PREFIX = "uefitool_bin_fix.py:"

def verify_dir_or_file(target_path):
    if not os.path.exists(target_path):
        print(f"[-] {FILE_PREFIX} {target_path} doesn't exist!\n")
    return os.path.isdir(target_path)

def get_mz_offset(target_path):
    with open(target_path, "rb") as f:
        return f.read().find(b"\x4D\x5A")

def get_file_size(target_path):
    if not target_path.is_file():
        print(f"{FILE_PREFIX} ")
        return os.path.getsize(target_path)

def get_destination_path(target_path):
    destination_path = Path(target_path)
    return destination_path.with_name(f"{destination_path.stem}_fixed{destination_path.suffix}")

def get_buffer_from_file(target_path):
    '''
        Returns the buffer from the 'MZ' header to the end of the binary
    '''
    with open(target_path, "rb") as f:
        mz_index = get_mz_offset(target_path)
        if not mz_index:
            print(f"[-] {FILE_PREFIX} Couldn't find a MZ header for file\n")              
            return 0
        
        f.seek(mz_index)
        return f.read() 

def write_buffer_to_file(buffer, destination_path):
    '''
        Receives the given buffer returned from get_buffer_from_file() function,
        and writes it to target_path
    '''
    with open(destination_path, "wb") as f:
        f.write(buffer)

    print(f"[+] {FILE_PREFIX} successfully written buffer to {destination_path}")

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
            if not file.is_file():
                print(f"[-] {FILE_PREFIX} Iterated file in directory isn't a file, Skipping!\n")
                continue
            
            mz_index = get_mz_offset(file)
            if not mz_index:
                print(f"[-] {FILE_PREFIX} Couldn't find a MZ header for iterated file, Skipping!\n")              
                continue

            current_file = str(current_file).encode("ascii", "ignore").decode("ascii")

            bin_buffer = get_buffer_from_file(current_file)
            if not bin_buffer:
                print(f"{FILE_PREFIX} failed getting buffer from source file, Skipping!\n")
                return

            destination_path = get_destination_path(current_file)
            write_buffer_to_file(bin_buffer, destination_path)

            """
            destination_path = Path(current_file)
            fixed_destination_file = destination_path.with_name(f"{destination_path.stem}_fixed{destination_path.suffix}")
            
            with open(current_file, "rb") as source_file_handle:
                with open(fixed_destination_file, "wb") as destination_File_handle:
                    source_file_size = get_file_size(current_file)
                    source_file_handle.seek(mz_index)

                    destination_File_handle.write(source_file.read()) 
                    print("[+] {FILE_PREFIX} Successfully written to {fixed_destination_file}!\n")                
            """
    else:
        current_file = str(args.path).encode("ascii", "ignore").decode("ascii")
        bin_buffer = get_buffer_from_file(current_file)
        destination_path = get_destination_path(current_file)
        write_buffer_to_file(bin_buffer, destination_path)

if __name__ == "__main__":
    main()


