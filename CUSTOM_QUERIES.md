# Five custom queries (domain: BLDC / FOC motor-control corpus)

Each answers correctly **with** the index and fails **without** it. Queries 2 & 3 are
genuine **semantic recall** — the distinctive query term is absent from the answering
chunks (verified by grep), so only dense retrieval can find them.

| # | Query | Type | Why it fits |
|---|---|---|---|
| 1 | "How does the DRV8323 keep both MOSFETs in a half-bridge from conducting at the same time, and how is that configured?" | grounded conceptual | answered from the DRV8323 dead-time / drive-config chunks; register detail unknown without the index |
| 2 | "Across my corpus, how do these designs keep the motor from losing sync at low speed?" | **semantic recall #1** | answering chunks discuss *sensorless BEMF observer / I-f open-loop startup* — the phrase "losing sync" appears in none of them |
| 3 | "How is integrator anti-windup handled in the current and speed control loops?" | **semantic recall #2** | answering chunks discuss *integral term limiting / PI output saturation* — "anti-windup" appears in zero corpus docs |
| 4 | "Compare how the DRV8323 and the TMC6200 approach phase-current sensing." | cross-doc synthesis | pulls chunks from two different gate-driver datasheets and contrasts |
| 5 | "What gate-drive configuration and current-sensing approach does the TMC6200 recommend for a 3-phase BLDC motor?" | grounded conceptual | grounded in the TMC6200 datasheet chunks; fails without the index |

Proof method (per spec §10.3): each query captured **with-index** (corpus indexed) and
**without-index** (empty `state/`). For #2 and #3, grep the answering chunk for the query's
distinctive term and show 0 hits.
