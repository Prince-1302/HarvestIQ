
from pathlib import Path
import hashlib
import csv
import sys

# Original monthly CSV folder
DATA_FOLDER = Path(
    r"F:\OneDrive\HarvestIQ Internship LogicVeda\HarvestIQ-1\Data\BANSAL_paddy_wheat_book_Dec25_Nov26"
)

# Where the checksum record will be saved
OUTPUT_FOLDER = Path("data/processed")
BASELINE_FILE = OUTPUT_FOLDER / "raw_checksums_before.csv"


def calculate_checksum(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def get_checksums():
    files = sorted(DATA_FOLDER.glob("*.csv"))

    return {
        file.name: calculate_checksum(file)
        for file in files
    }


def save_baseline():
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    checksums = get_checksums()

    with open(BASELINE_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["source_file", "sha256_checksum"])

        for filename, checksum in checksums.items():
            writer.writerow([filename, checksum])

    print(f"Baseline saved for {len(checksums)} files.")
    print(f"Record: {BASELINE_FILE}")


def verify_checksums():
    if not BASELINE_FILE.exists():
        print("Baseline not found. Run baseline first.")
        return

    with open(BASELINE_FILE, newline="") as file:
        reader = csv.DictReader(file)
        original = {
            row["source_file"]: row["sha256_checksum"]
            for row in reader
        }

    current = get_checksums()

    if original.keys() != current.keys():
        print("FAIL: File names or file count have changed.")
        print("Original files:", sorted(original))
        print("Current files:", sorted(current))
        return

    all_match = True

    for filename in sorted(original):
        if original[filename] == current[filename]:
            print(f"MATCH: {filename}")
        else:
            print(f"MISMATCH: {filename}")
            all_match = False

    if all_match:
        print("\nSUCCESS: All original CSV files are unchanged.")
    else:
        print("\nWARNING: Some CSV files have changed.")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("baseline", "verify"):
        print("Use: python loading_tests_task1/check_raw_file_checksums.py baseline")
        print("Or:  python loading_tests_task1/check_raw_file_checksums.py verify")
    elif sys.argv[1] == "baseline":
        save_baseline()
    else:
        verify_checksums()
