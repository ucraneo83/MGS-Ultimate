# ASSET FORMATS

*Stub — filled during Milestone B2 / C2 from hands‑on inspection, not assumption.*

Known starting points (verified via tooling READMEs, to be confirmed against real files):
- **MGS1 (PSX):** DAR (archive), DIR (PSX archive), STG (PSX stage), **KMD (model)**, PCX (texture),
  VOX (audio), `demo` (cutscene), `radio`/`gcl` (dialog/script), `gcx`. Tools: `mint`,
  `mgs_compilation_tools`.
- **Twin Snakes (GameCube):** **KMY (model)**, **MAR (animation)**. Tool: `kmy2obj` (KMY→OBJ export
  only; triangle format only partially reverse‑engineered publicly).
- **Interchange target (Branch B models):** GLTF → `mint` → KMD.
