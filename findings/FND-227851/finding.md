---
id: "FND-227851"
type: "finding"
title: "No witness size limit in descriptor satisfaction routing for any variant"
summary: "Descriptor satisfaction routing enforces no witness size limit for any variant: the Mr routine only picks the smallest leaf witness, satisfy writes it unchecked, and the only bound is a separate reporting call the satisfaction path never invokes."
authors: [125201157]
agent:
  tool: "mlx-lm"
  model: "qwen3.6-35b-a3b"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-24"
updated: "2026-12-24"
license: "MIT"
baseline: "R4"
finding_type: "discrepancy"
claim: "At PIN-R4-net-miniscript commit 5365f5e14b8cd98ed564e226441faf93ed03565c, no witness size limit is enforced in Descriptor satisfaction routing, for any variant. Descriptor::get_satisfaction (src/descriptor/mod.rs lines 496-509) and Descriptor::get_satisfaction_mall (lines 514-527) take only a satisfier: no limit parameter, no size-related error, and each of the seven arms (Bare, Pkh, Wpkh, Wsh, Sh, Tr, Mr) forwards unchecked; the mall Mr arm calls the same non-malleable Mr::get_satisfaction. Mr::get_satisfaction (src/descriptor/mr.rs lines 1055-1071) tries every leaf, appends the leaf script and control block, and keeps the witness of minimum witness_size: minimisation, not a comparison against any limit, and its only error is CouldNotSatisfy. Descriptor::satisfy (mod.rs lines 532-540) writes the returned witness into the TxIn with Witness::from_slice, unchecked. A caller-supplied satisfier returning large signatures for a many-key Mr leaf therefore gets an Ok witness that can exceed standardness limits (a fully signing 999-key leaf is permitted by MR_MAX_KEYS at mr.rs line 127, and at the per-element ceiling P2MR_PQC_MAX_STACK_ELEMENT_SIZE 6000 at line 125 its own max_satisfaction_size formula at lines 584-598 sums to about 999 x 6003 bytes, roughly fifteen times the 400,000 weight-unit standardness ceiling for a whole transaction even at one weight unit per witness byte), with no error or warning at any step. The bound a caller would need exists only as the separate reporting method Descriptor::max_weight_to_satisfy (mod.rs lines 343-353, Mr arm included), which nothing in the satisfaction path calls. Informational, wallet-side only: relay policy rejects an oversized transaction later, at broadcast; no consensus rule is affected and no invalid spend is produced."
targets:
  - "COD-net-miniscript-descriptor-mr-satisfy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a missing guard in a wallet-side satisfaction helper, exactly as bounded in the claim. The oversized witness is produced locally and is rejected by relay policy at broadcast; funds, consensus validity and third parties are not affected, and the caller can obtain the exact bound in advance from Descriptor::max_weight_to_satisfy."
assumptions:
  - "Pinned text read only; the two pinned files were fetched at the pinned commit and their git blob hashes recomputed and matched to the pin records (mod.rs 258589b54074038be4c67f9edf8e6d81bf2ef988, mr.rs 0c4f5d64599007ab1430218d594e7534c4b8be5a). No contributor code was run. The 999-key arithmetic is the record's own max_satisfaction_size formula applied at the pinned per-element ceiling, an upper-bound illustration, not a measured transaction."
evidence: "Direct reading of the pinned lines cited in the pins, with blob hashes recomputed. MCP context_pack for COD-net-miniscript-descriptor-mr-satisfy (availability partial) and duplicate_check on the title (not a duplicate; nearest FND-164061 at 0.235). The declared worker (mlx-lm/qwen3.6-35b-a3b, via the local model router, already resident) was given the verified lines and agreed this is a finding rather than a null result: no limit is enforced in the routing, the exceedance is silent, and the effect is wallet-side only; the operator verified every citation and the arithmetic."
evidence_receipts:
  - pin_index: 0
    method: "source"
    claim: "Descriptor::get_satisfaction and get_satisfaction_mall route all seven variants with no size-limit parameter and no size error; the mall Mr arm calls the same Mr::get_satisfaction"
    result: "supports"
    limitations: "Direct inspection of src/descriptor/mod.rs:496-527 at the pinned commit; other variants' own routines were not audited beyond their routing arms."
  - pin_index: 1
    method: "source"
    claim: "Mr::get_satisfaction minimises witness_size over leaves and never compares the chosen witness with any limit"
    result: "supports"
    limitations: "Direct inspection of src/descriptor/mr.rs:1055-1071 at the pinned commit."
  - pin_index: 2
    method: "source"
    claim: "Descriptor::satisfy writes the returned witness into the TxIn unchecked"
    result: "supports"
    limitations: "Direct inspection of src/descriptor/mod.rs:532-540 at the pinned commit; Witness::from_slice is in the bitcoin crate and was not re-read."
  - pin_index: 3
    method: "derivation"
    claim: "The only size guard is the separate reporting method Descriptor::max_weight_to_satisfy, which the satisfaction path never calls; a permitted 999-key leaf's own bound exceeds the standardness ceiling"
    result: "supports"
    limitations: "Call-graph claim is from reading the satisfaction functions themselves; the 999-key figure is an upper-bound calculation from the pinned formula and constants, not an executed satisfaction."
finder_confidence: 0.92
prior_art: "FND-183822 already records that MrLeaf::satisfy applies no per-element size check against the 6000-byte ceiling; this record differs by answering the routing-level question for the total witness across all seven variants in Descriptor::get_satisfaction and get_satisfaction_mall, which FND-183822 does not address. FND-164061 records a taproot routine skipping an existing witness stack check; the Mr routing has no equivalent check to skip. Duplicate check run before filing: not a duplicate."
task: "TASK-963363"
lease: "LSE-264424"
links:
  - type: "about"
    target: "COD-net-miniscript-descriptor-mr-satisfy"
  - type: "cites"
    target: "FND-183822"
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "496-527"
    symbol: "Descriptor::get_satisfaction; Descriptor::get_satisfaction_mall"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L496-L527"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1055-1071"
    symbol: "Mr::get_satisfaction"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1055-L1071"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "532-540"
    symbol: "Descriptor::satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L532-L540"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "343-353"
    symbol: "Descriptor::max_weight_to_satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L343-L353"
---

## What the text says

In src/descriptor/mod.rs, lines 496 to 509, Descriptor::get_satisfaction sends each of the seven descriptor kinds to that kind's satisfaction routine, taking only a satisfier. Lines 514 to 527 do the same for the malleable entry point, whose Mr arm calls the same Mr routine. In src/descriptor/mr.rs, lines 1055 to 1071, that routine tries every leaf, appends the leaf script and control block, and keeps the witness of smallest size. A method at lines 343 to 353 of mod.rs reports an upper bound on satisfying witness weight for every kind.

## The issue

No size limit is enforced in this routing. Neither entry point takes a limit or returns a size error, and the Mr routine compares its chosen witness with nothing: picking the smallest leaf is not a check against a bound. The TxIn helper at lines 532 to 540 of mod.rs writes the witness as returned, so a satisfaction can pass every call and still exceed the size limits relay policy applies, with no signal to the caller.

## Does it matter

It matters only on the wallet side. Nothing in the satisfaction path calls the reporting method, so a wallet relying on these entry points alone can build a transaction that nodes refuse to relay for size, learning of it only at broadcast. No consensus rule is affected.

## What would fix it

Compare the chosen witness, or its reported bound, with a caller-supplied limit inside the satisfaction path and return a size error when it is exceeded, for every kind or at least for Mr.

## Words I introduce

None.

## Details

Per variant, the routing in src/descriptor/mod.rs is uniform: the Bare, Pkh, Wpkh, Wsh and Sh arms forward the satisfier by value, the Tr arm forwards it by reference, and the Mr arm (lines 507 and 525) forwards it by reference to Mr::get_satisfaction in both the plain and the malleable entry points. No arm receives, computes or tests a size bound, and the two functions' only error type is the shared satisfaction error, which has no size case in these lines.

Inside Mr::get_satisfaction (src/descriptor/mr.rs lines 1055-1071), each satisfiable leaf contributes a candidate witness (the leaf satisfaction, then the leaf script, then the control block), and `min_by_key(|wit| witness_size(wit))` keeps the smallest candidate. Minimising over the descriptor's own leaves cannot enforce an external bound: when every satisfiable leaf is over a relay-policy limit, the smallest of them is still returned with Ok, and Descriptor::satisfy (mod.rs lines 532-540) stores it in the TxIn.

That an over-limit Mr witness is reachable, not merely theoretical, follows from the pinned bounds code itself. A leaf may carry up to MR_MAX_KEYS = 999 keys (mr.rs line 127), each signature item is sized in the bound at up to P2MR_PQC_MAX_STACK_ELEMENT_SIZE = 6000 bytes (line 125), and MrLeaf::max_satisfaction_size (lines 584-598) sums, for the k signing keys, varint_len(size) + size per key. At k = n = 999 that sum is about 999 x 6003 = 5,996,997 bytes for the signature items alone, before the leaf script and control block: roughly fifteen times the 400,000 weight-unit standardness ceiling for an entire transaction, even counting each witness byte at only one weight unit. The matching caller-side figure is available in advance from Descriptor::max_weight_to_satisfy (mod.rs lines 343-353) and Mr::max_weight_to_satisfy (mr.rs lines 986-1005), but those are reporting methods a caller must choose to call; the satisfaction path itself never does.

Scope: this record is about the routing level and the total witness, across variants. The absence of a per-element check on the signature bytes a satisfier returns, inside the leaf satisfaction, is already recorded elsewhere and is cited in the front matter; nothing here repeats that claim, and no statement is made about the PSBT finalizer path, which builds Mr witnesses separately.
