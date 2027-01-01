# FaceKit engineering roadmap

[Application and setup](README.md)

## Current scope

The private FastAPI service runs a quantized MobileNetV2 model and queries a SQLite registry of labels and benchmark results. The hosted input is a 160 × 160 single-channel crop. The separate Flask application uses local checkpoints.

The phases below are planned. Each exit check must pass before the next phase. Performance thresholds are proposed release criteria.

## Phase 1 · Immediate hardening and technical debt

**Verify the model, labels and pixels as a unit**

- [x] `inference/prepare.py` compares model size with the benchmark. Add a trusted release manifest for the model digest, ordered labels, expected tensor dimensions and normalization. Reject a same-size changed model or shuffled classes before release.
- [x] In `inference/main.py` test the 25,600-byte contract, missing authorization, cross-site requests and a failed interpreter call. Validate that pixel values 0 and 255 map to −1 and 1 across all three replicated channels.

**Exit check** — Run a synthetic grayscale crop through both the reference and deployed preprocessing paths. Fail on a shape mismatch, invalid scores or the wrong label order. Confirm that malformed requests never enter the interpreter lock.

**Phase 1 verification** — Packaged tests compare synthetic grayscale ramp preprocessing and validate the digest, class order, invalid input rejection and interpreter failures. Mobile and desktop Chrome sent the expected bytes to the live model. A consented real-world crop remains a separate validation step.

## Phase 2 · Production infrastructure and CI/CD

**Build isolated inference releases**

- [x] Create a multi-stage Python 3.12 Dockerfile with a wheel builder for `inference/requirements.txt`. Mount a prepared private release into Docker Compose for tests. Keep raw crops, training outputs and the sibling owner-key file outside build context and public artifacts.
- [x] In GitHub Actions lint `inference/`, run the existing `tests/test_pipeline.py` and `tests/test_web.py` in their training environment, then test the release contract in a separate protected job. Supply each environment with its own owner credential.

**Exit check** — Probe `/api/health` and `/api/metrics` on Vercel preview. Verify authenticated prediction with an approved fixture and rejection of an anonymous request. Restore the prior trusted bundle on failure, checking that its key has not been revoked.

**Phase 2 delivery** — See [container release](README.md#container-release) for reproducible checks, deployment gates and rollback.

## Phase 3 · Observability and benchmarking

**Make performance comparisons reproducible**

- [ ] Log structured request outcome, preprocessing duration, time waiting on the lock, interpreter time and model version. Exclude images, access tokens, per-person labels and prediction payloads.
- [ ] Benchmark the same held-out split and label order for each export. Store macro F1, per-class recall, top-label agreement with the reference, binary size, cold start and warm p95. Keep health-check inferences separate.

**Exit check** — Attach an aggregate report to each candidate. Require a review for macro F1 loss above one percentage point or a warm p95 increase above 20% on matched hardware.

## Phase 4 · Advanced feature expansion

**Show where model exports disagree**

- [ ] Extend the metrics route with an approved per-class confusion table and the evaluation split version. Let reviewers compare two exports by label without re-uploading images.
- [ ] Show sample sizes and label uncertainty alongside score differences. Avoid any claim that a dataset label reveals a person’s mental state.

**Exit check** — For a known pair of exports, reproduce the offline aggregate deltas and render the same values in a keyboard-accessible table. The comparison must make no prediction request.
