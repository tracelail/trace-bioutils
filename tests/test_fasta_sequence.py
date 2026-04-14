"""Tests for trace_bioutils.fasta and trace_bioutils.sequence."""

import tempfile
from pathlib import Path

import pytest

from trace_bioutils.fasta import read_fasta, write_fasta
from trace_bioutils.sequence import filter_sequences


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def sample_fasta(tmp_path: Path) -> Path:
    """Write a small FASTA file and return its path."""
    content = (
        ">seq1 description here\n"
        "ATGCATGCATGC\n"
        ">seq2\n"
        "NNNNNNNNNN\n"
        ">seq3\n"
        "ATGC\n"
    )
    fasta_file = tmp_path / "test.fasta"
    fasta_file.write_text(content)
    return fasta_file


@pytest.fixture
def long_sequences() -> dict[str, str]:
    """Sequences of varying length and N content for filter tests."""
    return {
        "long_clean":  "ATGC" * 60,        # 240 bp, 0% N   → keep
        "long_dirty":  "N" * 300,           # 300 bp, 100% N → drop
        "short_clean": "ATGC" * 10,         # 40 bp, 0% N    → drop (too short)
        "borderline":  "ATGC" * 50 + "N",  # 201 bp, <1% N  → keep
    }


# ── read_fasta ────────────────────────────────────────────────────────────────

def test_read_fasta_returns_dict(sample_fasta: Path) -> None:
    result = read_fasta(sample_fasta)
    assert isinstance(result, dict)


def test_read_fasta_correct_ids(sample_fasta: Path) -> None:
    result = read_fasta(sample_fasta)
    assert set(result.keys()) == {"seq1", "seq2", "seq3"}


def test_read_fasta_strips_description(sample_fasta: Path) -> None:
    """Only the bare ID (before first space) should be the key."""
    result = read_fasta(sample_fasta)
    assert "seq1" in result
    assert "seq1 description here" not in result


def test_read_fasta_sequence_content(sample_fasta: Path) -> None:
    result = read_fasta(sample_fasta)
    assert result["seq1"] == "ATGCATGCATGC"


def test_read_fasta_accepts_path_object(sample_fasta: Path) -> None:
    result = read_fasta(sample_fasta)
    assert len(result) == 3


def test_read_fasta_accepts_string_path(sample_fasta: Path) -> None:
    result = read_fasta(str(sample_fasta))
    assert len(result) == 3


# ── write_fasta ───────────────────────────────────────────────────────────────

def test_write_fasta_creates_file(tmp_path: Path) -> None:
    out = tmp_path / "out.fasta"
    write_fasta({"seq1": "ATGC"}, out)
    assert out.exists()


def test_write_fasta_roundtrip(tmp_path: Path) -> None:
    """Sequences written then read back should be identical."""
    original = {"seq1": "ATGC" * 30, "seq2": "CGTA" * 20}
    out = tmp_path / "roundtrip.fasta"
    write_fasta(original, out)
    recovered = read_fasta(out)
    assert recovered == original


def test_write_fasta_line_wrapping(tmp_path: Path) -> None:
    """Default line width is 60; a 120-bp sequence should wrap to 2 lines."""
    out = tmp_path / "wrap.fasta"
    write_fasta({"seq1": "A" * 120}, out)
    lines = out.read_text().splitlines()
    # lines[0] = >seq1, lines[1] and lines[2] = sequence chunks
    assert lines[0] == ">seq1"
    assert len(lines[1]) == 60
    assert len(lines[2]) == 60


def test_write_fasta_custom_line_width(tmp_path: Path) -> None:
    out = tmp_path / "wide.fasta"
    write_fasta({"seq1": "A" * 120}, out, line_width=80)
    lines = out.read_text().splitlines()
    assert len(lines[1]) == 80


# ── filter_sequences ──────────────────────────────────────────────────────────

def test_filter_keeps_long_clean(long_sequences: dict[str, str]) -> None:
    result = filter_sequences(long_sequences)
    assert "long_clean" in result


def test_filter_drops_high_n(long_sequences: dict[str, str]) -> None:
    result = filter_sequences(long_sequences)
    assert "long_dirty" not in result


def test_filter_drops_short(long_sequences: dict[str, str]) -> None:
    result = filter_sequences(long_sequences)
    assert "short_clean" not in result


def test_filter_keeps_borderline(long_sequences: dict[str, str]) -> None:
    result = filter_sequences(long_sequences)
    assert "borderline" in result


def test_filter_empty_input() -> None:
    assert filter_sequences({}) == {}


def test_filter_custom_min_length() -> None:
    seqs = {"short": "ATGC" * 5}  # 20 bp
    assert filter_sequences(seqs, min_length=10) == seqs
    assert filter_sequences(seqs, min_length=100) == {}


def test_filter_custom_max_n() -> None:
    seqs = {"half_n": "ATGC" * 5 + "N" * 20}  # 40 bp, 50% N
    assert filter_sequences(seqs, min_length=10, max_n_content=0.6) == seqs
    assert filter_sequences(seqs, min_length=10, max_n_content=0.4) == {}


def test_filter_case_insensitive_n_count() -> None:
    """Lowercase n should be counted the same as uppercase N."""
    seqs = {"lower_n": "atgc" * 5 + "n" * 20}  # 40 bp, 50% n
    result = filter_sequences(seqs, min_length=10, max_n_content=0.4)
    assert "lower_n" not in result
