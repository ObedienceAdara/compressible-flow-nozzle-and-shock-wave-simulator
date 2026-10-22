# Reference data

This directory documents external reference distributions for the NASA Glenn Research Center's Converging–Diverging Verification (CDV) Nozzle case. The reference text files are maintained by NASA at their source URLs; this repository currently records links and case metadata rather than copying the files locally.

**Primary source:** https://www.grc.nasa.gov/www/wind/valid/cdv/cdv.html

NASA describes the CDV case as steady, inviscid, non-heat-conducting air flow. The listed comparison files contain one-dimensional analytical centerline distributions—not experimental measurements. They are appropriate for code verification when the implemented geometry, gas assumptions, boundary conditions and units match.

## Reference files

Each `.gen` file is plain text with axial coordinate plus pressure or Mach values. Keep the original file header and source attribution when downloading or transforming these data.

| Exit pressure / total pressure | Published regime | Static pressure distribution | Mach distribution |
|---:|---|---|---|
| 0.89 | Subsonic, isentropic | [axial.Pex.p89.gen](https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Pex.p89.gen) | [axial.Mex.p89.gen](https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Mex.p89.gen) |
| 0.75 | Internal normal shock in diffuser | [axial.Pex.p75.gen](https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Pex.p75.gen) | [axial.Mex.p75.gen](https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Mex.p75.gen) |
| 0.16 | Supersonic, isentropic | [axial.Pex.p16.gen](https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Pex.p16.gen) | [axial.Mex.p16.gen](https://www.grc.nasa.gov/www/wind/valid/cdv/axial.Mex.p16.gen) |

## Source geometry and conditions

NASA documents:
- Axial domain: 0–10 in.
- Throat: x = 5 in, A = 1.0 in².
- Inlet area: 2.5 in².
- Exit area: 1.5 in².
- Plenum/total pressure: 1.0 psi.
- Plenum/total temperature: 100 deg R.
- The area law is piecewise cosine; the exact formula is implemented in `nozzleflow.geometry.nasa_cdv_area`.

The machine-readable metadata is stored at [examples/nasa_cdv_case.json](../../examples/nasa_cdv_case.json).

## Parsing notes

1. Preserve the source headers as metadata; skip non-numeric lines when parsing.
2. Columns are axial coordinate in inches and either static pressure in psi or Mach number.
3. Pressure can be compared as p/p0 because the documented total pressure is 1.0 psi, but a production comparison routine should still implement the explicit nondimensionalisation.
4. In the p_exit = 0.75 psi shock case, both sides of the discontinuity appear at nearly the same x coordinate (about 7.5623 in). Do not fit a smooth curve through those two points or let an interpolator erase the jump.
5. Preserve raw source files unchanged if they are later checked into this repository; put converted/cleaned derivative files in a separate directory and document the transformation.

## Further benchmark options

- **NASA/NPARC verification archive:** https://www.grc.nasa.gov/www/wind/valid/archive.html
- **Sod shock tube:** linked from the NPARC archive. A useful future test for a one-dimensional Euler finite-volume solver because the reference solution includes a shock, contact discontinuity and rarefaction.
- **NASA NACA Report 1135:** https://www.nasa.gov/wp-content/uploads/2023/03/equations-tables-charts-compressibleflow-report-1135.pdf. A primary reference for perfect-gas compressible-flow and shock relations.

Follow the source's own citation and redistribution terms. Never label analytical reference values as laboratory measurements.
