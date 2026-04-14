"""Utility functions for reading and writing FASTA files."""

from pathlib import Path


def read_fasta(filepath: str | Path) -> dict[str, str]:
    """Read a FASTA file and return sequences as a dictionary.

    Parameters
    ----------
    filepath : str | Path
        Path to the FASTA file.

    Returns
    -------
    dict[str, str]
        Dictionary with sequence IDs as keys and sequences as values.

    Examples
    --------
    >>> sequences = read_fasta("data/raw/sequences.fasta")
    >>> print(list(sequences.keys())[:3])
    ['seq1', 'seq2', 'seq3']

    """
    sequences: dict[str, str] = {}
    current_id: str | None = None
    current_seq: list[str] = []

    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if current_id is not None:
                    sequences[current_id] = "".join(current_seq)
                current_id = line[1:].split()[0]
                current_seq = []
            else:
                current_seq.append(line)

    if current_id is not None:
        sequences[current_id] = "".join(current_seq)

    return sequences


def write_fasta(
    sequences: dict[str, str],
    filepath: str | Path,
    line_width: int = 60,
) -> None:
    """Write sequences to a FASTA file.

    Parameters
    ----------
    sequences : dict[str, str]
        Dictionary with sequence IDs as keys and sequences as values.
    filepath : str | Path
        Path to the output FASTA file.
    line_width : int, optional
        Number of characters per sequence line. Default is 60.

    Examples
    --------
    >>> sequences = {"seq1": "ATGC", "seq2": "CGTA"}
    >>> write_fasta(sequences, "data/processed/filtered.fasta")

    """
    with open(filepath, "w") as f:
        for seq_id, sequence in sequences.items():
            f.write(f">{seq_id}\n")
            for i in range(0, len(sequence), line_width):
                f.write(f"{sequence[i:i + line_width]}\n")
