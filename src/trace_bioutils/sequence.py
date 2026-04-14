"""Sequence filtering and processing utilities."""

from __future__ import annotations

import argparse
from pathlib import Path

from trace_bioutils.fasta import read_fasta, write_fasta


def filter_sequences(
    sequences: dict[str, str],
    min_length: int = 200,
    max_n_content: float = 0.1,
) -> dict[str, str]:
    """Filter sequences based on length and N content.

    Parameters
    ----------
    sequences : dict[str, str]
        Dictionary with sequence IDs as keys and sequences as values.
    min_length : int, optional
        Minimum sequence length to keep. Default is 200.
    max_n_content : float, optional
        Maximum fraction of Ns allowed. Default is 0.1 (10%).

    Returns
    -------
    dict[str, str]
        Filtered dictionary of sequences.

    Examples
    --------
    >>> seqs = {"s1": "ATGC" * 60, "s2": "N" * 300}
    >>> filtered = filter_sequences(seqs, min_length=200, max_n_content=0.1)
    >>> list(filtered.keys())
    ['s1']

    """
    filtered: dict[str, str] = {}
    for seq_id, sequence in sequences.items():
        if len(sequence) < min_length:
            continue
        n_fraction = sequence.upper().count("N") / len(sequence)
        if n_fraction <= max_n_content:
            filtered[seq_id] = sequence
    return filtered


def process_sequences_cli() -> None:
    """Entry point for the process-sequences CLI command."""
    parser = argparse.ArgumentParser(
        description="Filter sequences by length and N content."
    )
    parser.add_argument("input_file", type=Path, help="Input FASTA file")
    parser.add_argument("output_file", type=Path, help="Output FASTA file")
    parser.add_argument(
        "--min-length",
        type=int,
        default=200,
        help="Minimum sequence length (default: 200)",
    )
    parser.add_argument(
        "--max-n",
        type=float,
        default=0.1,
        help="Maximum fraction of Ns allowed (default: 0.1)",
    )
    args = parser.parse_args()

    print(f"Reading sequences from {args.input_file}")
    sequences = read_fasta(args.input_file)
    print(f"Read {len(sequences)} sequences")

    filtered = filter_sequences(sequences, args.min_length, args.max_n)
    print(f"Filtered to {len(filtered)} sequences")

    write_fasta(filtered, args.output_file)
    print(f"Wrote filtered sequences to {args.output_file}")
