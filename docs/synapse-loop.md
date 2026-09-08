# Octavius in the SYNAPSE memory LOOP

[SYNAPSE v5.67.2](https://github.com/JosephOIbrahim/Synapse/releases/tag/v5.67.2)
uses a small existing part of Octavius: anonymous stage creation, sublayer
composition and readback of a private context view. This integration required
repairs in SYNAPSE's host adapter, not changes to Octavius's core.

## Qualified sources

| Component | Source used for qualification |
|---|---|
| SYNAPSE | [v5.67.2, `7d121ea1`](https://github.com/JosephOIbrahim/Synapse/commit/7d121ea1d3abbd4847f277399514c80a639b25b1) |
| Octavius | [`1fbc090`](https://github.com/JosephOIbrahim/Octavius/commit/1fbc0907cb3dcec345d40c601ef9b2221480365d) |
| Moneta | [v1.2.0-rc3, `c4a6218`](https://github.com/JosephOIbrahim/Moneta/commit/c4a6218aabde668a7499cc7efd32e0e48e78bf83) |
| Hanish | [v0.2.0, `b82e334`](https://github.com/JosephOIbrahim/Hanish/commit/b82e33492282911d22b5eb4091596c1eb88160da) |

The real-substrate checks used Houdini 22.0.400's Python 3.13 and USD 0.26.5.
The qualified Octavius commit follows the `v0.9.0` tag; its package metadata
still declares `0.0.0`. Use the source commit for reproduction. This record does
not qualify untested future revisions or the entire agent-formation system.

## Composition boundary

SYNAPSE filters context to a named set of data fields before invoking a worker.
That worker uses `src.stage.topology.create_stage`,
`src.stage.composer.add_sublayer` and `compose_stage`. It authors the serialized
context in a private anonymous layer, composes it into an anonymous stage, and
checks that the source layer and readback remain unchanged. Retaining anonymous
layer edits when composing is part of the consumer's regression coverage.

The worker returns structured JSON, including a context digest and source
provenance. SYNAPSE performs the context allowlisting; Octavius performs USD
composition. The `context_only` scope does not claim semantic sanitization by
Octavius, composition of production geometry, or access to an artist's live USD
stage. Production references, payloads and arbitrary metadata are not imported.

Octavius currently exports a generic `src` package. SYNAPSE therefore loads it in
a bounded isolated subprocess through `SYNAPSE_OCTAVIUS_ROOT`, using the explicit
`SYNAPSE_LOOP_PYTHON` executable. This avoids importing that namespace into
Houdini's live Python process. The worker neither owns Moneta memory nor imports
Hanish. Missing or incompatible paths report unavailable.

## Place in the artist-controlled loop

The cycle connects Moneta recall, this private context view, Hanish's
forecast-before-dispatch and observed outcome, and durable Moneta feedback for
the next operation. The host LOOP is off by default. This composition step does
not spawn agents, run coordination ticks, call a model, select an action, change
an approved graph, or train a predictor. Artist instructions remain authoritative.

## Verification when this seam changes

See the host-owned [worker](https://github.com/JosephOIbrahim/Synapse/blob/v5.67.2/python/synapse/loop/worker.py)
and [configuration guide](https://github.com/JosephOIbrahim/Synapse/blob/v5.67.2/docs/MEMORY_LOOP_REPAIR.md).
From the pinned SYNAPSE checkout, configure `MONETA_SRC`,
`SYNAPSE_TEST_LOOP_PYTHON`, `SYNAPSE_TEST_HANISH_ROOT` and
`SYNAPSE_TEST_OCTAVIUS_ROOT`, then run:

```text
python -m pytest tests/test_loop_integration.py -q
```

These checks exercise real private composition, context limits, second-operation
recall and failure recovery. Missing runtime skips do not qualify this path.
The [release qualification](https://github.com/JosephOIbrahim/Synapse/releases/tag/v5.67.2)
records the observed live integration and fresh-process readback; it does not
qualify production-scale latency, arbitrary Solaris graphs or full agent formation.
