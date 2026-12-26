# Artifact accessibility and integrity report

## Verified

- Public repository: `https://github.com/AGENTHRO-UTCC/WHEN`
- Verified remote HEAD: `60eacaa4a44b7f72840583d72d206bcda1b3b964`
- Local `runs/WHEN_evidence_bundle_v16.zip` SHA-256: `8C12278A07BC6F0819150310C342A5D8E5799867E70053F4E4AF0635858AA989`
- The value matches `runs/ARCHIVE_SHA256.txt`.
- The archive extracted successfully into a fresh audit directory and contained 172 files.
- No credential, secret, token, model-weight, GGUF, safetensors, or PEM-like file was found. The two `.bin` files are archived E04b numeric data, not model weights.

## Not verified / submission gate

The public repository tree at the verified HEAD does not contain `runs/WHEN_evidence_bundle_v16.zip` or `runs/extension/REPRODUCE.md`. Consequently, the archive is not claimed to be reviewer-accessible from GitHub. The local archive and checksum are preserved for author-controlled release; no upload or push was performed.

## Reproduction

Local replay instructions remain in `runs/extension/REPRODUCE.md`. Offline analysis and replay can be performed from the local checkout and archive, but public reviewer download cannot be independently verified until an author publishes or supplies an authorized reviewer-accessible artifact.
