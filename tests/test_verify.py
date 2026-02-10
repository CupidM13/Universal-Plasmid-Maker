import sys
import os
import re
import argparse

# Default path to markers (adjust if your folder structure is different)
DEFAULT_MARKERS = os.path.join("data", "input", "markers.tab")

def load_markers_simple(tab_file):
    """
    Reads markers.tab to map Enzyme Name -> DNA Sequence.
    Returns a dict: {'EcoRI': 'GAATTC', 'BamHI': 'GGATCC', ...}
    """
    db = {}
    if not os.path.exists(tab_file):
        print(f"⚠️  WARNING: Markers file not found at {tab_file}. Cannot verify restrictions.")
        return db

    with open(tab_file, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if "Category" in line or "---" in line or not line.strip(): continue
            parts = [p.strip() for p in line.split('|')]
            if len(parts) < 3: continue
            
            # Handle table columns
            if len(parts) >= 4: name_col, desc_col = parts[2], parts[3]
            else: name_col, desc_col = parts[1], parts[2]
            
            name = name_col.split('(')[0].strip()
            # Extract sequence (ACGT...)
            match = re.search(r'\b([ACGT]{4,})\b', desc_col, re.IGNORECASE)
            if match and name:
                db[name] = match.group(1).upper()
    return db

def get_requested_features(design_file):
    """
    Parses Design file to find what the user explicitly wanted.
    Returns a set of names: {'BamHI', 'HindIII', 'AmpR', ...}
    """
    requested = set()
    if not os.path.exists(design_file):
        return requested

    with open(design_file, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('*') and ',' in line:
                parts = line.split(',')
                # feature_name is usually the 2nd item (e.g. "BamHI_site, BamHI")
                req_name = parts[1].strip()
                requested.add(req_name)
    return requested

def verify_plasmid(output_file, design_file, markers_file):
    print(f"\n🧪  Running Verification on: {os.path.basename(output_file)}")
    print(f"    Design File: {os.path.basename(design_file)}")

    # 1. Check Output Exists
    if not os.path.exists(output_file):
        print("❌ CRITICAL FAIL: Output file does not exist.")
        return

    # 2. Load Data
    seq_map = load_markers_simple(markers_file)
    requested_features = get_requested_features(design_file)
    
    with open(output_file, 'r') as f:
        # Read sequence, ignore headers
        seq = "".join(line.strip() for line in f if not line.startswith(">")).upper()

    # 3. Basic Stats
    if len(seq) < 500:
        print(f"❌ FAIL: Sequence too short ({len(seq)} bp).")
    else:
        print(f"✅ PASS: Valid Length ({len(seq)} bp).")

    print("-" * 40)
    print("🔍  Constraint Checks (Automated):")
    
    # 4. The "Negative" Constraint Check (Removal of Unwanted Sites)
    # Logic: If an enzyme is in markers.tab BUT NOT in Design file -> It must be ABSENT.
    
    constraint_violations = 0
    checked_count = 0
    
    for enzyme_name, dna_seq in seq_map.items():
        # Skip if the user actually asked for it
        if enzyme_name in requested_features:
            continue
            
        # If we are here, this enzyme is "Unwanted". Check if it exists.
        if dna_seq in seq:
            print(f"❌ FAIL: Found unwanted restriction site '{enzyme_name}' ({dna_seq}).")
            print(f"        (Constraint Violated: {enzyme_name} was not in Design but appeared in Output)")
            constraint_violations += 1
        else:
            # Silent pass for clean sites (too many to print all)
            checked_count += 1

    if constraint_violations == 0:
        print(f"✅ PASS: {checked_count} unrequested restriction sites were successfully removed/absent.")
        print(f"        (Including EcoRI, if applicable)")
    else:
        print(f"⚠️  WARNING: {constraint_violations} unrequested sites found. (Did you clean the input?)")

    # 5. The "Positive" Check (Presence of Requested Items)
    print("-" * 40)
    print("🔍  Assembly Checks:")
    found_count = 0
    missing_count = 0
    
    for req in requested_features:
        # We can only check if we know the sequence (i.e., it's in markers.tab)
        # We skip checking Antibiotics here because they are huge/internal logic.
        if req in seq_map:
            target_seq = seq_map[req]
            if target_seq in seq:
                print(f"✅ Found: {req}")
                found_count += 1
            else:
                print(f"❌ MISSING: Requested feature '{req}' not found in output.")
                missing_count += 1
    
    if missing_count == 0:
        print(f"✅ PASS: All {found_count} verifiable design features are present.")
    
    print("\n" + "="*40 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Plasmid Verification Tool")
    parser.add_argument("output_file", help="Path to constructed plasmid (.fa)")
    parser.add_argument("--design", help="Path to original Design file (for constraint checking)", default=None)
    parser.add_argument("--markers", help="Path to markers.tab", default=DEFAULT_MARKERS)
    
    args = parser.parse_args()
    
    # Auto-guess design file if not provided (assumes standard naming)
    # e.g. outputs/pUC19_constructed.fa -> data/input/Design_pUC19.txt
    if args.design is None:
        base = os.path.basename(args.output_file).replace("_constructed.fa", "").replace(".fa", "")
        # Try a few common locations
        candidates = [
            f"data/input/Design_{base}.txt",
            f"data/test_cases/{base}/Design_{base}.txt",
            "data/input/Design_pUC19.txt" # Fallback
        ]
        for c in candidates:
            if os.path.exists(c):
                args.design = c
                break
    
    if args.design and os.path.exists(args.design):
        verify_plasmid(args.output_file, args.design, args.markers)
    else:
        print("⚠️  Cannot run full constraint check: Design file not found.")
        print(f"   (Try using --design to specify it manually)")
        # Run simple verify if no design found
        verify_plasmid(args.output_file, "INVALID_PATH", args.markers)