## Summary

Describe the implementation or documentation change and the engineering question it addresses.

## Model and units

- [ ] Governing equation, algorithm or requirement is identified.
- [ ] Units and sign conventions are explicit.
- [ ] Assumptions and applicability limits are documented.
- [ ] Analytical relations remain separate from any future finite-volume discretization.

## Verification evidence

- [ ] Tests added or updated for relevant limiting cases and invalid inputs.
- [ ] `python -m pytest -q` passes.
- [ ] `python examples/verify_release_snapshot.py` passes if baseline evidence or release metadata changed.
- [ ] Full suite regenerated if numerical behaviour, solver logic, data loading or plotting changed.
- [ ] Reference comparisons use matching geometry, boundary conditions and units.
- [ ] Any discontinuity (normal shock) is handled without interpolation across the jump.
- [ ] Changed numerical values and their reasons are recorded.

## Documentation and release impact

- [ ] README / model equations / verification plan updated if needed.
- [ ] Verification is not mislabeled as experimental validation.
- [ ] Release metadata, citation version and changelog remain consistent if versioned files changed.
- [ ] New outputs are reproducible and have a source revision/environment record.

## Result changes

State whether the results changed. If they did, list the previous value, new value, unit and physical or numerical reason.

## Limitations and reviewer notes

List relevant limitations, open checks or reviewer questions.
