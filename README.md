# How Many Labels Keep EM Fast When Follow-Up Fails?

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25473335-blue.svg)](https://doi.org/10.5281/zenodo.25473335) · Originally published 2026-12-21 ([10.5281/zenodo.25473336](https://doi.org/10.5281/zenodo.25473336))

Tavis Rudd · December 2026

[Manuscript (PDF)](https://tavisrudd.github.io/tropical-missing-information/main.pdf) · [TeX source](main.tex) · [Build](#building-the-paper)

## Overview

Suppose two laboratories can resolve the same missing distinction. One tests a rare category. The other has to screen a much larger group. How many extra tests must a study budget for if it needs to keep working when either laboratory closes?

A channel can reveal several directions of information at once. Test each
candidate subspace by listing the channels that reach beyond it at the
required scale. Under one failure each list that needs protection must
contain two purchased channels. A short list identifies the failure to try.
The same calculation gives the sampling fractions for a target spending
order. The last two sections explain why choosing the channels becomes
harder when the allowed rate of progress tends to zero.

## Building the paper

Use `make check` to verify the statement records and reproduce the PDF.
Use `make update` to rebuild it. The [statement records](verification/README.md)
describe the analytic evidence and the scope of the checks.

## AI assistance

This project was developed with extensive assistance from OpenAI Codex and
Anthropic Claude. Under the author's direction, the systems assisted with
proof exploration, literature research, exact computation, verification,
and manuscript drafting and revision. The author checked the resulting
arguments, computations, code, and cited sources, reviewed and edited all
AI-assisted material, and assumes responsibility for all content.

## Citation

Tavis Rudd, *How Many Labels Keep EM Fast When Follow-Up Fails?*, December 2026.

## License

Creative Commons Attribution 4.0 International. [License text](LICENSE)
