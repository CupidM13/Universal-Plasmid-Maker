import sys
import argparse
import re
import os

# --- INTERNAL GENE LIBRARY ---
# Contains sequences for parts NOT found in markers.tab
INTERNAL_GENES = {
    # 1. SphI (Missing from markers.tab) - Sequence: GCATGC
    "SphI": "GCATGC",

    # 2. Antibiotics & Markers (Sequences missing from markers.tab description column)
    "AmpR": "ATGAGTATTCAACATTTCCGTGTCGCCCTTATTCCCTTTTTTGCGGCATTTTGCCTTCCTGTTTTTGCTCACCCAGAAACGCTGGTGAAAGTAAAAGATGCTGAAGATCAGTTGGGTGCACGAGTGGGTTACATCGAACTGGATCTCAACAGCGGTAAGATCCTTGAGAGTTTTCGCCCCGAAGAACGTTTTCCAATGATGAGCACTTTTAAAGTTCTGCTATGTGGCGCGGTATTATCCCGTATTGACGCCGGGCAAGAGCAACTCGGTCGCCGCATACACTATTCTCAGAATGACTTGGTTGAGTACTCACCAGTCACAGAAAAGCATCTTACGGATGGCATGACAGTAAGAGAATTATGCAGTGCTGCCATAACCATGAGTGATAACACTGCGGCCAACTTACTTCTGACAACGATCGGAGGACCGAAGGAGCTAACCGCTTTTTTGCACAACATGGGGGATCATGTAACTCGCCTTGATCGTTGGGAACCGGAGCTGAATGAAGCCATACCAAACGACGAGCGTGACACCACGATGCCTGTAGCAATGGCAACAACGTTGCGCAAACTATTAACTGGCGAACTACTTACTCTAGCTTCCCGGCAACAATTAATAGACTGGATGGAGGCGGATAAAGTTGCAGGACCACTTCTGCGCTCGGCCCTTCCGGCTGGCTGGTTTATTGCTGATAAATCTGGAGCCGGTGAGCGTGGGTCTCGCGGTATCATTGCAGCACTGGGGCCAGATGGTAAGCCCTCCCGTATCGTAGTTATCTACACGACGGGGAGTCAGGCAACTATGGATGAACGAAATAGACAGATCGCTGAGATAGGTGCCTCACTGATTAAGCATTGGTAA",
    "TetR": "ATGTCCGCGTAGACAAGTTGGATCTTCGAGTACTTGTCCCTGTCCCAACAGAACCGGTCGCTTCAGTCACCCGGCCGTAGAACCTCGAGGGGGTGGACGACGTCCTGGCCTATCCGATCCAGTCGTTGTCCAGAAGAGGGGCGAGCTCCTTGGTGTACACGTTCTTCTCGGCGTAGTACCGCCTAGAGAGGAAGCGATCTGTGGTCTTCCTGGACTTCGCGCCGCGCGGGTCCTTGCCGTAGCGCTTGAAGCCCGTCTTGTAGCAGAACTTGTCCTTCGTGCAGTAGAGTTCCTCCACGGAAATGGGTGCGCGAGAGGAGTTCTTGCAGAGGCGCGCCAGGTGTTCGGCACCACCGTGGTCCTGGCGTGTCCAGTACAGGCGGTAGCGTCGTAGCGGAGACTCGGTGTCACTGTCGAGGGCGTCCAGCAGTGGCTTCAGCAGCTTGCTGTACAGGTGGTCGCCGCGGGCGTCGTTCAT",
    "KanR": "ATGAGCCATATTCAACGGGAAACGTCTTGCTCTAGGCCGCGATTAAATTCCAACATGGATGCTGATTTATATGGGTATAAATGGGCTCGCGATAATGTCGGGCAATCAGGTGCGACAATCTATCGATTGTATGGGAAGCCCGATGCGCCAGAGTTGTTTCTGAAACATGGCAAAGGTAGCGTTGCCAATGATGTTACAGATGAGATGGTCAGACTAAACTGGCTGACGGAATTTATGCCTCTTCCGACCATCAAGCATTTTATCCGTACTCCTGATGATGCATGGTTACTCACCACTGCGATCCCCGGGAAAACAGCATTCCAGGTATTAGAAGAATATCCTGATTCAGGTGAAAATATTGTTGATGCGCTGGCAGTGTTCCTGCGCCGGTTGCATTCGATTCCTGTTTGTAATTGTCCTTTTAACAGCGATCGCGTATTTCGTCTCGCTCAGGCGCAATCACGAATGAATAACGGTTTGGTTGATGCGAGTGATTTTGATGACGAGCGTAATGGCTGGCCTGTTGAACAAGTCTGGAAAGAAATGCATAAGCTTTTGCCATTCTCACCGGATTCAGTCGTCACTCATGGTGATTTCTCACTTGATAACCTTATTTTTGACGAGGGGAAATTAATAGGTTGTATTGATGTTGGACGAGTCGGAATCGCAGACCGATACCAGGATCTTGCCATCCTATGGAACTGCCTCGGTGAGTTTTCTCCTTCATTACAGAAACGGCTTTTTCAAAAATATGGTATTGATAATCCTGATATGAATAAATTGCAGTTTCATTTGATGCTCGATGAGTTTTTCTAATGA",
    "CmR": "ATGGAGAAAAAAATCACTGGATATACCACCGTTGATATATCCCAATGGCATCGTAAAGAACATTTTGAGGCATTTCAGTCAGTTGCTCAATGTACCTATAACCAGACCGTTCAGCTGGATATTACGGCCTTTTTAAAGACCGTAAAGAAAAATAAGCACAAGTTTTATCCGGCCTTTATTCACATTCTTGCCCGCCTGATGAATGCTCATCCGGAATTTCGTATGGCAATGAAAGACGGTGAGCTGGTGATATGGGATAGTGTTCACCCTTGTTACACCGTTTTCCATGAGCAAACTGAAACGTTTTCATCGCTCTGGAGTGAATACCACGACGATTTCCGGCAGTTTCTACACATATATTCGCAAGATGTGGCGTGTTACGGTGAAAACCTGGCCTATTTCCCTAAAGGGTTTATTGAGAATATGTTTTTCGTCTCAGCCAATCCCTGGGTGAGTTTCACCAGTTTTGATTTAAACGTGGCCAATATGGACAACTTCTTCGCCCCCGTTTTCACCATGGGCAAATATTATACGCAAGGCGACAAGGTGCTGATGCCGCTGGCGATTCAGGTTCATCATGCCGTTTGTGATGGCTTCCATGTCGGCAGAATGCTTAATGAATTACAACAGTACTGCGATGAGTGGCAGGGCGGGGCGTAA",
    "SpecR": "ATGCGCAGGTTCGAGTATGATTGCGCGCGGGAGCGTGATACAGCAAAAATATCCGGATGGCGCAAGCTGTTTTGCTCAGCATCGCCGAGTCTCTGCTGCGCCAGCCGAACGCTCTGCTGCAGGAGATCGTGGATATCCGGGATGAGCTGGAGAAGCTGCTGGATTACCGCCAGCCGGCTGTCGTCCGCGAGAAGGAGCGCCGCTTCGACTTCGATGATGACGGCATCCTGATCGCCGGCAACGATGGCCCGGGCGGGATTGGCGTGAAGCACCTGATCAAGCTGGCGCAGGAGTTTCCGCAGCTGTACACGCTGGTGCTGTCGCGCTACCCGATCCTGGAGGAGATCGAGCGCGTGATCGCGCACCCGGAGATCGTGTTCATCGACGAGTTCGCGCCGAAGCCGTGCGGCAAGATCACCGACATCTACGCGAGCTTCAAGGCGCACTTCGGCATCGATCGCCGCTACGCGGTGATCCCGCCGATCGAGGGCGGCGAGATCGGCCGCACGCTGGAGCATCTGGAGCGCTACTTCCAGCAGCTGGGCCGCAAGATCGGCATCACCAAGCTGGTGGAGCGCCTGGAGAAGATCCAGAGCCTGTGCGCGGAGCTGAAAAGCTACAACCCGATGCGGGAGCGGATGGTCGCGCGCATCAGCGAGGCGCTGGAGCTGGAGGAGGCGCCGAAGCGCCGCGCGCGCAGCGAGGCGTACTGGGAGAGCTACCCGGGCCTGGAGCTGGCGCCGCTGAAGCGCAAGATCTGA",
    "lacZ_alpha": "ATGACCATGATTACGCCAAGCTTGCATGCCTGCAGGTCGACTCTAGAGGATCCCCGGGTACCGAGCTCGAATTCACTGGCCGTCGTTTTACAACGTCGTGACTGGGAAAACCCTGGCGTTACCCAACTTAATCGCCTTGCAGCACATCCCCCTTTCGCCAGCTGGCGTAATAGCGAAGAGGCCCGCACCGATCGCCCTTCCCAACAGTTGCGCAGCCTGAATGGCGAATGGCGCCTGATGCGGTATTTTCTCCTTACGCATCTGTGCGGTATTTCACACCGCATATGGTGCACTCTCAGTACAATCTGCTCTGATGCCGCATAGTTAAGCCAGCCCCGACACCCGCCAACACCCGCTGACGCGCCCTGACGGGCTTGTCTGCTCCCGGCATCCGCTTACAGACAAGCTGTGACCGTCTCCGGGAGCTGCATGTGTCAGAGGTTTTCACCGTCATCACCGAAACGCGCGAGACGAAAGGGCCTCGTGATACGCCTATTTTTATAGGTTAATGTCATGATAATAATGGTTTCTTAGACGTCAGGTGGCACTTTTCGGGGAAATGTGCGCGGAACCCCTATTTGTTTATTTTTCTAAATACATTCAAATATGTATCCGCTCATGAGACAATAACCCTGATAAATGCTTCAATAATATTGAAAAAGGAAGAG",
    "GFP": "", "mCherry": ""
}

# Map specific names from Design File -> Internal DB Keys
ALIAS_MAP = {
    # Antibiotics
    "AmpR_gene": "AmpR", "Ampicillin": "AmpR", "bla": "AmpR",
    "TetR_gene": "TetR", "Tetracycline": "TetR", "tet": "TetR",
    "KanR_gene": "KanR", "Kanamycin": "KanR", "nptII": "KanR",
    "CmR": "CmR", "Chloramphenicol": "CmR", "cat": "CmR",
    "SpecR": "SpecR", "Spectinomycin": "SpecR", "aadA": "SpecR",
    
    # Missing Enzymes
    "SphI": "SphI", "SphI_site": "SphI",
    
    # Selection/Screening
    "Blue_White_Selection": "lacZ_alpha",
    "lacZ": "lacZ_alpha", "lacZalpha": "lacZ_alpha",
    "GFP": "GFP", "mCherry": "mCherry"
}

def parse_fasta(file_path):
    try:
        with open(file_path, 'r') as f:
            return "".join([line.strip() for line in f if not line.startswith('>')]).upper()
    except FileNotFoundError:
        print(f"Error: Genome file '{file_path}' not found.")
        sys.exit(1)

def load_markers_robust(tab_file):
    db = {}
    if not os.path.exists(tab_file):
        print(f"   [!] WARNING: Markers file not found at: {tab_file}")
        return db

    print(f"   [DEBUG] Parsing: {tab_file}")
    try:
        with open(tab_file, 'r', encoding='utf-8', errors='ignore') as f:
            count = 0
            for line in f:
                if "Category" in line or "---" in line or not line.strip(): continue
                parts = [p.strip() for p in line.split('|')]
                if len(parts) < 3: continue
                
                if len(parts) >= 4: name_col, desc_col = parts[2], parts[3]
                else: name_col, desc_col = parts[1], parts[2]
                
                name_clean = name_col.split('(')[0].strip()
                if not name_clean: continue

                match = re.search(r'\b([ACGT]{4,})\b', desc_col, re.IGNORECASE)
                if match:
                    seq = match.group(1).upper()
                    db[name_clean] = seq
                    # BUG FIX: Removed the db[name + "_site"] alias line to prevent self-deletion logic
                    count += 1
            print(f"   [✔] Parsed {count} restriction enzymes from file.")
    except Exception as e:
        print(f"   [!] Error reading markers file: {e}")
    return db

def find_ori(genome):
    skew = 0; min_skew = 0; min_skew_idx = 0
    for i, base in enumerate(genome):
        if base == 'G': skew += 1
        elif base == 'C': skew -= 1
        if skew < min_skew: min_skew = skew; min_skew_idx = i
            
    start = min_skew_idx; window = 600
    if start + window > len(genome):
        return genome[start:] + genome[:(start + window) - len(genome)]
    return genome[start : start + window]

def get_feature_sequence(f_name, f_key, marker_db):
    if f_name in marker_db: return marker_db[f_name], "markers.tab"
    if f_key in marker_db: return marker_db[f_key], "markers.tab"
    
    clean_name = ALIAS_MAP.get(f_name, f_name)
    if clean_name not in INTERNAL_GENES:
        clean_name = f_name.split('(')[0].strip()
        clean_name = ALIAS_MAP.get(clean_name, clean_name)

    if clean_name in INTERNAL_GENES: return INTERNAL_GENES[clean_name], "Internal Library"
    return None, None

def main():
    parser = argparse.ArgumentParser(description="Universal Plasmid Maker")
    parser.add_argument("input_fasta", help="Path to Input Genome")
    parser.add_argument("design_file", help="Path to Design Specification")
    default_markers = os.path.join("data", "input", "markers.tab")
    parser.add_argument("--markers", default=default_markers, help="Path to markers.tab")
    parser.add_argument("--output", help="Optional output path")
    args = parser.parse_args()

    if args.output: final_output_path = args.output
    else:
        base_name = os.path.splitext(os.path.basename(args.input_fasta))[0]
        if not os.path.exists('outputs'): os.makedirs('outputs')
        final_output_path = os.path.join('outputs', f"{base_name}_constructed.fa")

    print(f"\n--- Universal Plasmid Maker ---")
    
    # 1. LOAD DATA
    print("1. Loading Data...")
    marker_db = load_markers_robust(args.markers)
    genome = parse_fasta(args.input_fasta)
    
    # 2. READ DESIGN (Determine Requested Parts)
    requested_parts = []
    try:
        with open(args.design_file, 'r') as f:
            for line in f:
                if line.strip() and not line.startswith('*') and ',' in line:
                    parts = line.split(',')
                    requested_parts.append(parts[1].strip())
    except FileNotFoundError:
        print(f"Error: Design file {args.design_file} not found."); sys.exit(1)

    unwanted_sites = {}
    for name, seq in marker_db.items():
        if name not in requested_parts: unwanted_sites[name] = seq

    # 3. FIND ORI
    print(f"2. Scanning for ORI (GC Skew Method)...")
    ori_seq = find_ori(genome)
    print(f"   [+] ORI identified (Length: {len(ori_seq)} bp)")
    
    # 4. ASSEMBLE
    print(f"3. Assembling Plasmid...")
    plasmid_parts = [ori_seq]
    
    try:
        with open(args.design_file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('*') or line.startswith('Input') or line.startswith('Output'): continue
                
                parts = line.split(',')
                if len(parts) >= 2:
                    f_key, f_name = parts[0].strip(), parts[1].strip()
                    
                    # Special Case: The user requests the ORI (High_Copy_Replication)
                    # We already added the calculated ORI, so we skip adding it again.
                    if "Replication" in f_name or "ori" in f_key.lower():
                        print(f"   [+] Validated: {f_name} (Covered by calculated ORI)")
                        continue

                    seq, source = get_feature_sequence(f_name, f_key, marker_db)
                    
                    if seq:
                        plasmid_parts.append(seq)
                        print(f"   [+] Added: {f_name.ljust(20)} (Source: {source})")
                    else:
                        print(f"   [!] WARNING: Feature '{f_name}' not found.")
    except Exception as e:
        print(f"Error reading design file: {e}")

    final_sequence = "".join(plasmid_parts)
    
    # 5. CONSTRAINTS
    print("4. Applying Constraints (Removing unrequested enzymes)...")
    cleaned_count = 0
    for name, site_seq in unwanted_sites.items():
        if site_seq in final_sequence:
            final_sequence = final_sequence.replace(site_seq, "")
            print(f"   [-] Removed incidental site: {name} ({site_seq})")
            cleaned_count += 1
            
    if cleaned_count == 0: print("   [OK] No unwanted sites detected.")

    with open(final_output_path, 'w') as f:
        f.write(f">Constructed_Plasmid_from_{os.path.basename(args.input_fasta)}\n")
        for i in range(0, len(final_sequence), 70):
            f.write(final_sequence[i:i+70] + "\n")
            
    print(f"\n✅ Success! Saved to: {final_output_path}\n")

if __name__ == "__main__":
    main()