# Image to Three.js miner

Generates a Three.js module for a prompt image through the competition witness: drafts, selection, rewrites against
renders and a final pick, within the per-prompt budget. Every module is centered on the origin and scaled uniformly to
fit the unit cube.

Entry point: `main.py` -> `async generate(image, seed, witness) -> str | None`. The plan is `ACTIVE_PLAN` in
`miner404/versions.py`.

## Install

Use Python 3.13 on Linux x86_64 (glibc 2.34+) or macOS arm64 (13+). From this
miner's root, check out the SDK revision used for this setup. It provides the
launcher, the proof parameters and the miner runtime compatible with witness 0.3.0.

```sh
git clone https://github.com/404-Repo/404-gen-subnet.git ../404-sdk
git -C ../404-sdk checkout --detach 9fd95d9616cccfe93e8a5b89a6b47e54279e6501
python3.13 -m venv .venv-live
. .venv-live/bin/activate
python -m pip install -r requirements.txt ../404-sdk/miner-runtime
python -m pip check
```

## Generate for a round

Use a registered Finney SN17 hotkey and a local Codex subscription login on the
miner machine. Run the official launcher from a clean checkout of the submitted
miner commit. It reads the published prompts and seed from the competition branch.

```sh
sdk="$(cd ../404-sdk && pwd)"
python "$sdk/miner-runtime/run.py" --source "$PWD" --competition-branch main \
  --proof-parameters "$sdk/witness-server/worker/witness_pod/verifier/params" \
  --wallet-name miner --wallet-hotkey default
```

Replace the wallet names with the local names. For API billing, set
`OPENAI_API_KEY` locally and add `--api`. See the
[official miner guide](https://github.com/404-Repo/404-gen-subnet/blob/9fd95d9616cccfe93e8a5b89a6b47e54279e6501/miner-reference/README.md)
for authentication and round submission.

## Credits

This miner builds on [bujhmml/forge3d-4 at 646cfce](https://github.com/bujhmml/forge3d-4/tree/646cfce6ac2ba8e0aab9734ae477c11ce08b191d).
It keeps the comparison feedback attached to the selected candidate during local edits.

The pipeline is a fork of [TiltGilt/VertexLoom](https://github.com/TiltGilt/VertexLoom) at 2385ec1, itself built on
taohunter251/lark-ridge, SmoothTight/newvictor, Rabbit692/sedge-hollow and research-somthing-t/lumen-kit.

A budget reserve setting is adapted from the public round-5 submissions taohunter251/knot-stack and
bottleneck-earbud/plover-gate.

`miner404/patch.py` and the SEARCH/REPLACE edit format come from kaito0311/3d-gen-sub (MIT License, see `NOTICE.md`).
