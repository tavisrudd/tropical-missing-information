# Statement records

The proofs in this paper are analytic. No formal declarations or
computational premises are associated with the statements. The
coverage value `absent` applies to every row in `claims.json`.
In particular, the dependency graph records relationships in the
written argument. It does not certify the deductions.

Run `python3 verification/check_annotations.py` from the paper directory.
This checks the correspondence between labelled statements and rows,
the hashes of statements, proof targets, the bibliography keys and
conventions of imported results, and the graph. A statement hash uses
SHA-256 on the environment body after removing comments, formal and
Reader annotations, and collapsing whitespace. A change in proof alone does
not change that hash. No terminal hash applies.

After changing a statement, check its record against the new wording,
including the hypotheses and conclusion. Update the record as needed,
then run `python3 verification/check_annotations.py --refresh LABEL`
with the label or labels reviewed.

In `dependency-graph.dot`, an arrow runs from a prerequisite to its user.
Solid arrows give direct logical uses, dotted arrows connect imported
results to their applications, and any dashed arrows denote conceptual
context. The graph covers named results and the opening example.
Standing assumptions in the text and elementary deductions within
proofs are outside the graph. To regenerate it after checking a change
to the annotations, run
`python3 verification/check_annotations.py --write-graph`.
