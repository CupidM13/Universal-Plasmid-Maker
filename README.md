# Universal Plasmid Maker

**A bioinformatics tool for automated plasmid construction from unknown genomes.**

This software identifies the biological **Origin of Replication (ORI)** in a given genome sequence using GC Skew analysis and constructs a functional plasmid based on a user-provided design file. It automatically handles the retrieval of gene sequences (from an internal library or external database) and intelligently enforces negative constraints by removing unrequested restriction sites.

---

## 📂 Project Structure

Please maintain the following directory structure to ensure the tool and tests run correctly.

```text
Universal-Plasmid-Maker/
├── src/
│   └── plasmid_maker.py       # The main algorithm (ORI finder + Assembler)
│
├── tests/
│   └── test_verify.py         # The scientific verification script
│
├── data/
│   ├── input/
│   │   ├── markers.tab        # CRITICAL: Restriction enzyme database. Do not move.
│   │   ├── pUC19.fa           # Standard test genome
│   │   └── Design_pUC19.txt   # Standard design specification
│   │
│   └── test_cases/            # Additional test scenarios
│       ├── pBR322/            # Custom vector test case
│       └── e_coli/            # "Stress test" (Full bacterial genome)
│
└── outputs/                   # Generated plasmids are saved here
    ├── pUC19_constructed.fa       # (Included) Output from Standard Test
    ├── pBR322_constructed.fa      # (Included) Output from Custom Test
    └── E_Coli_K12_constructed.fa  # (Included) Output from Stress Test
```

---

## 🚀 Quick Start

⚠️ IMPORTANT SETUP:

1. Run from Root: All commands must be run from the Universal-Plasmid-Maker/ folder.
2. File Placement: They MUST be somewhere in the Universal-Plasmid-Maker/ folder for a successful run. Preferably, place your custom Genome (.fa) and Design (.txt) files into the data/input/ directory before running. 

**1. Run the Plasmid Maker**

**General Syntax:**
```bash
python src/plasmid_maker.py <path_to_genome.fa> <path_to_design.txt>
```

**Example:**
```bash
python src/plasmid_maker.py data/input/pUC19.fa data/input/Design_pUC19.txt
```

**2. Verify the Output (Optional)**

**General Syntax:**
```bash
python tests/test_verify.py <path_to_constructed_plasmid.fa> --design <path_to_original_design.txt>
```

**Example:**
```bash
python tests/test_verify.py outputs/pUC19_constructed.fa --design data/input/Design_pUC19.txt
```

---

## 📂 Input Requirements

To run the tool on a new organism or custom design, ensure your files are in place:

### 1. Genome File (`.fa` / `.fasta`)
A standard FASTA file containing the raw DNA sequence of the organism.
* *Example:* `data/input/pUC19.fa`

### 2. Design File (`.txt`)
A text file specifying the desired plasmid features. The format must be comma-separated: `Feature_Type, Feature_Name`.
* *Format:*
    ```text
    BamHI_site, BamHI
    AmpR_gene, Ampicillin
    ori_pMB1, High_Copy_Replication
    ```
* *Note:* Any restriction site found in the marker database but **not** listed in this file will be automatically removed from the final plasmid.

### 3. Markers Database (`markers.tab`)
**⚠️ IMPORTANT:** This file is located at `data/input/markers.tab`.
* **Do not move, rename, or delete this file.**
* The script relies on this specific path by default to load restriction enzyme definitions.

---

## ⚙️ How It Works

* **Universal ORI Finder:** Calculates `(G-C)/(G+C)` skew to mathematically locate the Origin of Replication in any provided sequence.
* **Smart Library:** Automatically pulls gene sequences (e.g., AmpR, KanR, lacZ) from an internal fallback library if they are missing from the input files.
* **Auto-Cleaning:** Detects "incidental" restriction sites (like EcoRI) in the assembled sequence and removes them if they were not explicitly requested in the design.

## 📝 Dependencies
* Python 3.x
* Standard libraries: `sys`, `os`, `re`, `argparse`
