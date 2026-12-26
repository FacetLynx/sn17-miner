# SN17 miner V37c Stop5

The miner carries geometry, lettering, materials and judge feedback across up to five refinement steps. The official launcher imports the async generate function from main.py.

## Install

Use Python 3.13 on Linux x86_64 (glibc 2.34+) or macOS arm64 (13+). From this
miner's root, check out the SDK revision used for this setup. It provides the
launcher, the proof parameters and the miner runtime compatible with witness 0.3.0.

```sh
git clone https://github.com/404-Repo/404-gen-subnet.git ../404-sdk
git -C ../404-sdk checkout --detach fe1029dc34aa96432cdb40bd36fd0cc61c7fd5f6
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
[official miner guide](https://github.com/404-Repo/404-gen-subnet/blob/fe1029dc34aa96432cdb40bd36fd0cc61c7fd5f6/miner-reference/README.md)
for authentication and round submission.

## Credits

Based on [bottleneck-earbud/sanderling-tarn-wick](https://github.com/bottleneck-earbud/sanderling-tarn-wick/tree/47c7f428b44c9eb15eadbf9d4b66ae8888a49755). Changes include edit history, the refinement limit and launcher integration. See NOTICE.md for the MIT-covered components. No general license for the remaining upstream code was identified.

## Verification before submission

The miner code from commit 1dcfc36b9030977a74278ba2122839eba8bf5e9f was tested on three local fixtures with Python 3.13 and the SDK pinned above. Two offline runs with different Python hash seeds produced identical sets of request and render hashes and byte-identical final JavaScript for each fixture. Each used 17 saved model responses. The reference JavaScript validator passed all three outputs.

Only one fixture matched the historical request hashes throughout. Two used older cached stages with different output token caps at request 200. The repeatability test reused their saved answers after checking all other request fields. This does not establish a successful [official replay](https://github.com/404-Repo/404-gen-subnet/blob/fe1029dc34aa96432cdb40bd36fd0cc61c7fd5f6/validation-worker/MANUAL_REPLAY.md). Official verification requires the frozen submission and its own witness records.

Before submitting, confirm upstream redistribution permissions and ensure the competition source collector can fetch the exact commit. Do not commit credentials, wallet material or witness traffic.
