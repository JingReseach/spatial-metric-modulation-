# Spatial Metric Modulation through Adaptive Velocity-Ratio Control

**Research author:** Jing Wu  
**Research date:** 26 December 2026  
**Published preprint:** [Zenodo record 25650398](https://zenodo.org/records/25650398)  
**Repository scope:** mathematical research companions, reproducible calculations and static figures. The manuscript is not included.

## Interactive models

| Model | HTML source / local launch | Static curves | Data |
|---|---|---|---|
| 1. Pure mathematical model | [Open](models/pure.html) | [Figure](figures/pure.png) | [Default calculation](data/pure-default.csv), [ratio sweep](data/pure-ratio-sweep.csv) |
| 2. One-metre scaled Earth–Moon | [Open](models/scaled-earth-moon.html) | [Figure](figures/scaled-earth-moon.png) | [Constants](data/scaled-earth-moon-constants.json), [ratio sweep](data/scaled-earth-moon-ratio-sweep.csv), [spatial profile](data/scaled-earth-moon-spatial-profile.csv), [probes](data/scaled-earth-moon-probes.csv) |
| 3. Full-scale Earth–Moon | [Open](models/full-scale-earth-moon.html) | [Figure](figures/full-scale-earth-moon.png) | [Constants](data/full-scale-earth-moon-constants.json), [ratio sweep](data/full-scale-earth-moon-ratio-sweep.csv), [spatial profile](data/full-scale-earth-moon-spatial-profile.csv), [probes](data/full-scale-earth-moon-probes.csv) |

The [interactive landing page](index.html) links to the standalone models, figures and data. Each HTML file is self-contained, bilingual and runs locally without network requests. Their original bytes are preserved; SHA-256 checksums are recorded in `original-html.sha256`.

## Supplementary interactive 3D visualisations

| Visualisation | Interactive HTML | Animated GIF |
|---|---|---|
| Pure radial metric embedding (single-source, non-uniform ratio) | [Open](visualizations/pure-radial-embedding.html) | [GIF](visualizations/pure-radial-embedding.gif) |
| Adaptive Earth–Moon metric embedding (uniform target ratio) | [Open](visualizations/adaptive-earth-moon-embedding.html) | [GIF](visualizations/adaptive-earth-moon-embedding.gif) |

These two spatial visualisations supplement the three numerical companions rather than add new physical experiments. The pure radial embedding uses the single-source profile F(r) = 1/(1 − a/r) in normalised coordinates, a = β(A)², and distinguishes local coefficient changes from integrated radial lengths; it is not the uniform-ratio pure mathematical model. The Earth–Moon rendering uses a constant target ratio along a chosen radial path, with illustrative visual height scaling. The animation changes a model parameter; it does not introduce a dynamical time dimension or constitute a four-dimensional spacetime solution. Both HTML files are self-contained. Original bytes, including GIFs, are recorded in `original-visualizations.sha256`. GIFs are standalone illustrations.

## Mathematical assumptions and domain

For fixed reference endpoints A and B on a chosen spatial slice, define a one-dimensional model:

- β = vₑ/v; v is an assigned positive input parameter, not a replacement of the physical constant c.
- F(β) = 1/(1 − β²), with 0 ≤ β &lt; 1. The endpoint β = 1 is singular.
- dℓ² = F(β) dr²; the modeled metric length is L = ∫ₐᵇ √F dr.
- For spatially uniform β, L(β) = (B − A)/√(1 − β²).
- Relative model-length reduction from β₀ to β₁ is C = 100[1 − √((1 − β₀²)/(1 − β₁²))] percent.

The pure model normalizes L₀ to 1 m for each chosen initial ratio. That fixes its corresponding reference gap Δx = √(1 − β₀²) m, which is held constant as the final ratio is varied.

Both Earth–Moon models use the same collinear static two-source approximation:

vₑ(r) = √[2G(Mₑ/r + Mₘ/(D − r))], A = Rₑ, B = D − Rₘ.

Nominal inputs: G = 6.67430 × 10⁻¹¹ m³ kg⁻¹ s⁻²; D = 384,400,000 m; Rₑ = 6,371,000 m; Rₘ = 1,737,400 m; Mₑ = 5.9722 × 10²⁴ kg; Mₘ = 7.342 × 10²² kg. The scaled model uses s = 1/D and scales all lengths by s and both masses by s³ (constant assumed density).

Adaptive input v(r) = vₑ(r)/β makes β uniform. Fixed input v = vₑ(A)/β instead holds the reference ratio at A and allows the local ratio β(r) = βvₑ(r)/vₑ(A) to vary. The two modes compare against their own respective initial lengths.

## Reproduction

The [calculation script](scripts/reproduce.py) independently implements the equations and the HTML models' 1,600-interval composite Simpson quadrature, with transformation r = A + (B − A)t², dr/dt = 2(B − A)t. For each of the initial and final states, and each control mode, a CSV in `data/` records every quadrature node, r, local β, F, Jacobian, Simpson weight, integrand and weighted contribution. Sum the last column to obtain the numerical integration in metres. In adaptive mode the HTML uses the exact uniform-coefficient formula; the node tables provide the numerical check.

All CSV lengths are metres and speeds are m/s unless explicitly named otherwise. CSV files are mathematical outputs, not observational data. The `*-ratio-sweep.csv` files provide the plotted coordinates, and `*-spatial-profile.csv` records escape speed, input speeds and local ratios. The β=0 Earth–Moon speed assignment is the formal infinite-input limit; displayed model controls exclude it.

Run from repository root with Python 3.12:

```sh
python -m pip install -r requirements.txt
python scripts/reproduce.py
sha256sum -c original-html.sha256
sha256sum -c original-visualizations.sha256
```

The script regenerates every CSV and figure, checks scale-invariant adaptive reduction and checks fixed-input quadrature convergence. Matplotlib is only required for the static figures. For interactive use, open the HTML files in any modern browser; no additional dependencies are needed.

### Matched example

For β₀ = 0.999 and β₁ = 0.05, all three uniform/adaptive models yield approximately 95.52338% relative reduction. See [summary.csv](data/summary.csv) for unrounded results and the fixed-input comparisons. Absolute model lengths differ with coordinate scale; relative reduction is scale-independent under this control condition.

## Limitations

This is a stipulated mathematical spatial metric, not a derived solution to the Einstein field equations or proof of physically compressed spacetime. The Earth–Moon potential is Newtonian, frozen and simplified, omitting orbital dynamics, spin, additional sources and relativistic two-body effects. Time, temporal dynamics and stress-energy are outside the model. A uniform positive one-dimensional metric coefficient can be removed by coordinate rescaling. Since F ≥ 1, the final modeled length is no shorter than the reference flat-coordinate gap; the percentage is measured against an initially enlarged model length near β = 1, not against an unperturbed physical distance or volume. The original HTML visual profiles are illustrative, not measurements of intrinsic curvature.

## Provenance and versioning

Research concept and author: Jing Wu. ChatGPT assisted model coding, numerical calculations, visualisation and documentation. No physical experiment was performed. Git commit history records the original HTML snapshot separately from the reproducibility package. The research author retains the rights to the material; no reuse license has been assigned by this repository.

### Verification commands

```sh
node scripts/test_formulae.mjs
# Optional real-browser test (install Chromium first)
python -m pip install playwright
python -m playwright install chromium
python scripts/test_models.py
```

The Node test executes each original HTML's JavaScript numerical functions in an isolated minimal DOM shim and compares the results with the generated CSV. The optional Playwright test additionally exercises mobile-size browser controls and language switching.
