# trace-bioutils

Personal bioinformatics utility library. Reusable tools that travel with every
project via pixi.

## Installation

In any project's `pixi.toml`:

```toml
[pypi-dependencies]
trace-bioutils = { git = "https://github.com/tracelail/trace-bioutils.git" }
```

Then `pixi install` handles the rest.

## Modules

### `trace_bioutils.fasta`

Read and write FASTA files.

```python
from trace_bioutils.fasta import read_fasta, write_fasta

sequences = read_fasta("data/raw/sequences.fasta")
write_fasta(sequences, "data/processed/output.fasta")
```

### `trace_bioutils.sequence`

Filter sequences by length and N content.

```python
from trace_bioutils.sequence import filter_sequences

filtered = filter_sequences(sequences, min_length=200, max_n_content=0.1)
```

Or via CLI:

```zsh
process-sequences input.fasta output.fasta --min-length 200 --max-n 0.05
```

## Development

```zsh
git clone https://github.com/tracelail/trace-bioutils.git
cd trace-bioutils
just setup
just check
```

## Adding a new utility

1. Add a new module to `src/trace_bioutils/` (e.g. `bam.py`)
2. Write tests in `tests/`
3. Commit and push — all projects using this package pick up changes on next `pixi update trace-bioutils`
