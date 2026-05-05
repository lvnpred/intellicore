PIPELINES: dict[str, list[str]] = {
    "diff":                 ["DiffProcessor"],
    "validate":             ["ValidationProcessor"],
    "schema_diff":          ["SchemaDiffProcessor"],
    "structural_coverage":  ["StructuralCoverageProcessor"],
    "a2a_diff":             ["A2ACardDiffProcessor"],
}
