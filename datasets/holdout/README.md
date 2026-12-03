# datasets/holdout/ (intentionally empty)

No holdout data is stored in this repository, and no holdout exists yet. Design: `docs/holdout-design.md`.

Holdout cases are held by a custodian outside CAPFORGE development, in storage outside the
`O-MetaMatrixLabs-O` organisation. A frozen holdout appears here only as a commitment hash in a
manifest. The validator fails if any other file is added here, and `.gitignore` excludes everything but this
README.
