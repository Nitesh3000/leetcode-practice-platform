# Learn section: coverage gaps

Audit of all 120 lessons in `learn/` (including the 20 planned AI lessons, treated as present). Counts today: System design 28 (all design), Design fundamentals 31, Software engineering 22, AI and ML 39. Tracks used exactly as the site defines them. Priority 1 is the most valuable; the first 15 are things a candidate will very likely be asked and currently has no lesson for.

## Headline findings

- System design has 28 classic designs but is missing several of the most-asked ones: Twitter/Instagram-style photo sharing, Google Drive-style docs are covered, but not a pastebin, a Google Maps/proximity service, a stock exchange/order book, a hotel/airbnb reservation, a job scheduler, a webhook/delivery system, a data pipeline/log analytics system, or an ad-click aggregator.
- Low level design is badly under-served: 2 lessons (parking lot, elevator/ATM). Real LLD rounds ask 15+ problems (LRU cache, rate limiter classes, splitwise, library, vending machine, tic-tac-toe, BookMyShow, logger, notification, text editor undo, chess).
- CS fundamentals (OS, networking, DB) are mostly covered at the "intro" level but miss: memory management/allocators, file systems and I/O models, IPC, HTTP versions, load-balancer layers, database internals (WAL, buffer pool, query execution), and Linux/debugging commands.
- Data structures and algorithms theory has only overview lessons; no dedicated lessons on trees/BST/balanced trees, graphs representation, union-find, segment trees, string algorithms, bit manipulation, greedy, backtracking, or two pointers/sliding window patterns.
- Cloud, devops and security basics are thin: no cloud services primer, IaC, secrets, networking in cloud (VPC), encryption fundamentals, or incident response.
- Behavioural has one lesson; no leadership, conflict, estimation, or "tell me about a failure" depth, and no system-design-round communication framework lesson.
- AI and ML: classical ML lacks SVM/kernels, naive Bayes, KNN, probabilistic/Bayesian thinking, hyperparameter tuning, ensembles (stacking), gradient-boosting internals, statistics and A/B testing, metrics for ranking/regression, and interpretability. Deep learning lacks batch/layer normalization, activation functions, initialization, autoencoders/VAE/GAN/diffusion theory, and transfer learning. LLM/applied AI lacks context-window/long-context management, structured output, caching/semantic cache, multi-agent/MCP, LLM security, data labelling and ML system-design building blocks (feature store, training pipeline, online/offline serving).

## Prioritised missing lessons

Format: slug | track | kind | scope | why interviewers ask it.

### Tier 1: very likely asked, no coverage

1. `lld-framework-and-uml` | Software engineering | concept | The LLD interview method: requirements, entities, relationships, class diagram, sequence, patterns to reach for, extensibility questions. | Every LLD round is scored on this process; candidates fail by jumping to code.
2. `lld-lru-cache-and-data-structure-design` | Software engineering | design | LRU/LFU cache, hash map plus linked list, thread-safe version, TTL, plus min-stack, iterator and time-based key-value store. | The single most common LLD/coding hybrid question.
3. `lld-vending-machine-and-state-pattern` | Software engineering | design | Vending machine, traffic light and order lifecycle with the State pattern and enums. | Classic state-machine design question.
4. `lld-splitwise-expense-sharing` | Software engineering | design | Users, groups, split strategies (equal, exact, percent), balance simplification. | Very frequent LLD question; tests strategy pattern and money handling.
5. `lld-bookmyshow-and-library-management` | Software engineering | design | Seat reservation with concurrency, holds and expiry, plus catalogue/loan/fine model. | Tests entity modelling plus double-booking correctness.
6. `lld-tic-tac-toe-and-chess` | Software engineering | design | Board games: board/piece abstraction, move validation, win detection, undo, extensibility to NxN. | Standard warm-up LLD; tests OOP and polymorphism.
7. `lld-logger-and-notification-library` | Software engineering | design | Logging framework with levels, appenders, async writes, chain of responsibility, observers. | Tests patterns (chain, observer, singleton pitfalls) and thread-safety.
8. `lld-rate-limiter-and-task-scheduler-classes` | Software engineering | design | In-process rate limiter, job scheduler, thread pool and blocking queue as classes. | Bridges concurrency theory and LLD; often asked at senior level.
9. `design-google-maps-proximity-service` | System design | design | Geohash/quadtree/S2, nearby search, routing at scale (Dijkstra/contraction hierarchies), ETA, tile serving. | Top-10 classic (Yelp, Uber, Maps); only ride-hailing touches geo today.
10. `design-photo-sharing-instagram` | System design | design | Upload pipeline, object storage, thumbnails, feed, CDN, likes/comments counters. | Extremely common; reuses news feed and storage but has its own trade-offs.
11. `design-pastebin-and-text-sharing` | System design | design | Key generation, storage, expiry, read-heavy caching, abuse handling. | Common warm-up, often paired with URL shortener; cheap to cover.
12. `design-job-scheduler-and-workflow-engine` | System design | design | Delayed and cron jobs, priority queues, exactly-once-ish execution, DAG orchestration (Airflow style). | Appears in senior rounds; ties to queues, locks and idempotency.
13. `design-hotel-reservation-airbnb` | System design | design | Inventory, overlapping date ranges, double-booking prevention, search plus availability, payments. | Common reservation variant; ticket booking only covers seats.
14. `design-ad-click-aggregator` | System design | design | Stream ingestion, windowed aggregation, dedupe, late events, lambda/kappa, exact versus approximate counts. | Canonical stream-processing design (also top-K, trending).
15. `design-ml-feature-store-and-training-pipeline` | System design | design | Offline/online feature store, point-in-time correctness, training/serving skew, retraining triggers, model registry. | Core ML system design building block; asked in every ML engineer loop.

### Tier 2: commonly asked, partial or shallow coverage

16. `design-webhook-delivery-system` | System design | design | Retries with backoff, signatures, ordering, dead-letter queue, tenant isolation. | Tests reliability thinking and idempotency in practice.
17. `design-stock-exchange-order-book` | System design | design | Matching engine, price-time priority, low-latency single-writer design, market data fan-out. | Frequent at fintech and senior loops.
18. `design-top-k-and-trending-system` | System design | design | Count-min sketch, heavy hitters, sliding windows, trending hashtags. | Canonical "approximate at scale" question; bloom filters lesson is adjacent only.
19. `design-log-aggregation-and-analytics-pipeline` | System design | design | Agents, Kafka, indexing, retention tiers, query layer (ELK style). | Tests pipeline design; metrics-monitoring does not cover logs.
20. `design-feature-flag-and-config-service` | System design | design | Rule evaluation, SDK caching, push versus poll, gradual rollouts, audit. | Increasingly common platform design question.
21. `design-recommendation-feedback-and-ab-testing-platform` | System design | design | Experiment assignment, metric pipelines, guardrail metrics, novelty effects. | ML/product loops ask how you would validate a model online.
22. `design-fraud-detection-system` | System design | design | Real-time scoring, feature freshness, rules plus model, human review loop, imbalanced labels. | Standard ML system design prompt.
23. `design-image-or-content-moderation-pipeline` | System design | design | Multi-stage classifiers, human review queue, latency/cost tiers, appeals. | Standard ML plus trust and safety design.
24. `design-multi-tenant-saas-platform` | System design | design | Tenant isolation models, noisy neighbours, per-tenant limits, billing metering. | Senior backend question; ties rate limiting and sharding.
25. `design-code-judge-or-online-ide` | System design | design | Sandboxed execution, queueing, resource limits, result streaming. | Directly relevant to this audience and a known LeetCode-style question.

### Tier 3: CS fundamentals (Software engineering unless noted)

26. `memory-management-and-allocators` | Software engineering | concept | Stack versus heap, fragmentation, malloc strategies, garbage collection families, leaks. | OS and language-runtime rounds; virtual memory lesson stops at paging.
27. `file-systems-and-io-models` | Software engineering | concept | Inodes, journaling, page cache, blocking vs non-blocking, epoll, mmap, zero copy. | Explains why Kafka/Nginx are fast; common senior OS question.
28. `ipc-signals-and-sockets` | Software engineering | concept | Pipes, shared memory, message queues, sockets, signals, zombie processes. | Standard OS fundamentals list item.
29. `http-evolution-and-websocket-handshake` | Design fundamentals | concept | HTTP/1.1, HTTP/2 multiplexing, HTTP/3 and QUIC, keep-alive, caching headers, status codes, idempotent verbs. | Web/backend rounds probe beyond "what happens when you type a URL".
30. `network-layers-and-load-balancer-l4-l7` | Design fundamentals | concept | OSI/TCP-IP model, NAT, subnets, CIDR, L4 vs L7, proxies and reverse proxies. | Networking basics for cloud and backend roles.
31. `database-internals-wal-buffer-pool` | Design fundamentals | concept | Write-ahead log, buffer pool, checkpointing, crash recovery, query execution operators. | Deepens ACID/indexing for senior and DB-heavy loops.
32. `redis-and-in-memory-data-structures` | Design fundamentals | concept | Redis types, persistence (RDB/AOF), eviction, cluster, common patterns (locks, rate limit, leaderboard). | Redis is asked directly in most backend interviews.
33. `nosql-data-modelling-dynamo-cassandra-mongo` | Design fundamentals | concept | Wide-column, document and key-value models, partition/sort keys, denormalisation, quorum tuning. | Needed to justify storage choices in designs; sql-vs-nosql is only the intro.
34. `search-indexing-inverted-index-elasticsearch` | Design fundamentals | concept | Inverted index, tokenisation, BM25/TF-IDF, shards and segments. | Required by search, typeahead and RAG (hybrid retrieval) designs.
35. `data-structures-trees-bst-balanced` | Software engineering | concept | BST, AVL/red-black idea, B-trees, heaps, tree traversals, LCA, serialisation. | DS theory rounds and follow-ups to coding problems.
36. `union-find-segment-tree-fenwick` | Software engineering | concept | Disjoint set with path compression, segment tree, BIT, when to use. | Advanced DSA follow-ups; graph overview mentions none of these in depth.
37. `string-algorithms-kmp-rolling-hash` | Software engineering | concept | KMP, Z, Rabin-Karp, tries recap, suffix structures, edit distance. | Asked as theory and as coding.
38. `coding-patterns-two-pointers-sliding-window-greedy-backtracking` | Software engineering | concept | Recognition guide: two pointers, sliding window, monotonic stack, greedy proofs, backtracking templates, bit tricks. | The pattern vocabulary candidates need to solve coding rounds.
39. `concurrency-patterns-producer-consumer-thread-pools` | Software engineering | concept | Producer-consumer, thread pools, semaphores, read-write locks, atomics, memory model, lock-free ideas. | Concurrency lesson covers races and deadlock only; this is the follow-up everyone asks.
40. `unix-linux-debugging-and-performance-basics` | Software engineering | concept | Core commands, top/strace/netstat, load average, finding CPU/memory/disk hotspots, profiling. | "Service is slow, what do you do?" is a staple.

### Tier 4: backend, cloud, devops, security, behavioural

41. `cloud-services-primer-aws-gcp-azure` | Design fundamentals | concept | Compute, storage, networking, managed DB and queue equivalents, serverless, regions/AZs, cost model. | Cloud vocabulary is assumed in design and devops rounds.
42. `infrastructure-as-code-and-config-management` | Design fundamentals | concept | Terraform/CloudFormation idea, immutable infrastructure, secrets management, environments. | DevOps basics; deployment lesson does not cover it.
43. `encryption-hashing-and-tls-fundamentals` | Software engineering | concept | Symmetric vs asymmetric, hashing and salting, signatures, key management, envelope encryption, certificates. | Security rounds ask this directly; web-security lesson assumes it.
44. `secure-design-threat-modelling-and-secrets` | Software engineering | concept | STRIDE, least privilege, defence in depth, secrets handling, supply chain and dependency risk, audit logs. | Senior security-aware design question.
45. `backend-api-practices-pagination-versioning-errors` | Software engineering | concept | Pagination (cursor vs offset), versioning, error model, validation, idempotency keys, OpenAPI, N+1. | Core backend interview topic; API design lesson is protocol-level.
46. `incident-response-and-on-call-debugging` | Software engineering | concept | Triage, mitigate before root cause, postmortems, rollback, communication. | Appears in senior and SRE loops and behavioural follow-ups.
47. `system-design-interview-framework` | System design | concept | Requirements, API, data model, high level, deep dive, bottlenecks, trade-off language, time management. | Process lesson that makes every other design lesson usable. (Note: track "System design" currently holds only kind design; this is a concept in that track.)
48. `behavioral-leadership-conflict-and-failure-stories` | Software engineering | concept | Story bank, conflict, ownership, ambiguity, mentoring, failure, "why this company", question to ask. | One lesson on STAR is not enough; senior loops are half behavioural.
49. `estimation-planning-and-technical-communication` | Software engineering | concept | Estimating work, scoping, trade-off writing, design docs, explaining to non-technical people. | Communication round material.

### Tier 5: AI and ML

50. `statistics-hypothesis-testing-and-ab-testing` | AI and ML | concept | p-values, power, sample size, confidence intervals, peeking, multiple comparisons, CUPED. | Data science and ML loops always include A/B testing.
51. `probability-and-bayesian-thinking-for-ml` | AI and ML | concept | Bayes rule, MLE vs MAP, naive Bayes, common distributions, expectation/variance, conditional independence. | Theory questions in every classical ML screen.
52. `svm-kernels-knn-and-naive-bayes` | AI and ML | concept | Margin, kernel trick, KNN and curse of dimensionality, naive Bayes assumptions. | Classic "compare algorithms" questions; only trees and linear models covered.
53. `gradient-boosting-xgboost-internals` | AI and ML | concept | Residual fitting, shrinkage, regularisation, XGBoost/LightGBM differences, bagging vs boosting, stacking. | Most-used tabular model; decision-trees lesson is too broad to go deep.
54. `hyperparameter-tuning-and-model-selection` | AI and ML | concept | Grid vs random vs Bayesian search, nested CV, early stopping, learning curves, calibration. | Practical ML question after metrics and CV.
55. `activations-initialization-and-normalization` | AI and ML | concept | ReLU family, vanishing/exploding gradients, Xavier/He, batch norm vs layer norm, residual connections. | Deep learning theory staple; backprop lesson skips these.
56. `generative-models-autoencoders-vae-gan-diffusion` | AI and ML | concept | Autoencoder, VAE ELBO idea, GAN training instability, diffusion intuition. | Asked in modern DL rounds; currently nothing on generative non-LLM models.
57. `transfer-learning-and-pretraining-objectives` | AI and ML | concept | Feature extraction vs fine-tuning, masked vs causal LM, encoder/decoder/BERT/GPT families, contrastive learning. | Links NLP basics and LLM lessons; common "BERT vs GPT" question.
58. `ranking-and-regression-metrics-and-interpretability` | AI and ML | concept | MAE/RMSE/R2, NDCG/MAP/MRR, calibration, SHAP/LIME, permutation importance. | Evaluation lesson is classification-centric; recommender and search roles need ranking metrics.
59. `llm-context-management-structured-output-and-caching` | AI and ML | concept | Context window limits, chunking/summarisation memory, JSON schema outputs, prompt and semantic caching. | Applied AI engineer interviews are mostly about these production concerns.
60. `multi-agent-mcp-and-workflow-orchestration` | AI and ML | concept | Planner/executor patterns, MCP, tool schemas, state and memory, failure handling, cost control. | Current agents lesson is one lesson for a very broad hot topic.
61. `llm-security-prompt-injection-and-data-privacy` | AI and ML | concept | Indirect injection, tool permission scoping, PII, data exfiltration, red-teaming. | Split from hallucination lesson; interviewers probe this separately.
62. `data-labelling-quality-and-active-learning` | AI and ML | concept | Label noise, annotator agreement, weak supervision, active learning, dataset versioning. | Data-centric AI is a recurring ML design follow-up.
63. `design-ml-search-ranking-system` | System design | design | Retrieval plus ranking stages, learning to rank, click feedback bias, query understanding. | Standard ML system design prompt that is neither recsys nor RAG.
64. `design-llm-chatbot-with-memory-and-safety` | System design | design | Conversation store, summarised memory, streaming, moderation, fallback models, cost. | Common applied AI design; RAG and serving designs do not cover chat state.

That is 64 candidates. If scope must be cut to 50, drop 20, 24, 36, 37, 49, 54, 57, 58, 62 and 64 first.

## Existing lessons to re-file or split

| Lesson | Issue | Action |
| --- | --- | --- |
| `tcp-vs-udp` | Software engineering, but `dns-http-tls-networking` (same subject) is Design fundamentals | Move one so networking lives in one track (Design fundamentals recommended) |
| `database-normalization`, `sql-joins-and-query-plans` | Database topics in Software engineering while `acid-transactions`, `indexing-btree-lsm` are in Design fundamentals | Consolidate DB theory in Design fundamentals, or consciously keep SQL practice in Software engineering and move normalization |
| `os-processes-threads`, `async-vs-threads-vs-processes`, `concurrency-locks-deadlock` | Three lessons with overlapping content | Merge the overlap or cross-link and sharpen scope; async lesson should own event loops and coroutines |
| `pub-sub-vs-queue` and `message-queues-kafka` | Heavy overlap | Keep short lesson but link; ensure Kafka lesson owns partitions/offsets/ordering |
| `rate-limiter` (design) and `rate-limiting-algorithms` | Same domain, two lessons | Fine, but check no duplicated algorithm walk-throughs |
| `lld-elevator-and-atm` | Two unrelated problems in one lesson | Split into `lld-elevator-system` and `lld-atm` |
| `design-patterns` | One lesson for 23 patterns | Split into creational, structural and behavioural, or at least add a "patterns that come up in LLD" lesson |
| `decision-trees-and-ensembles` | Trees, bagging, random forests and boosting in one | Split trees / bagging-RF / boosting (boosting depth is item 53) |
| `hallucination-and-guardrails` | Bundles hallucination, guardrails and prompt injection | Split injection/security out (item 61) |
| `ai-agents-tool-use` | Hot topic, single lesson | Split into tool use / function calling and agent loops, memory and multi-agent (item 60) |
| `nlp-basics` | "Bag of words to transformers" is too wide | Trim to classical NLP (BoW, TF-IDF, embeddings, NER, seq tasks) and leave transformers to `transformers-attention` |
| `evaluation-metrics` | Classification-only | Add regression and ranking metrics (item 58) |
| `supervised-learning-basics` | Overlaps `cross-validation-and-leakage` and `bias-variance-overfitting` | Keep as workflow overview; cross-link rather than repeat |
| `python-internals` | Language-specific while the audience also uses Java/JS/Go | Keep, but consider a companion "language runtime comparison" (GC, memory model) or rename track emphasis |
| `back-of-envelope`, `scalability-basics` | Fine in Design fundamentals | Optionally add the system-design framework lesson (item 47) alongside; track "System design" holds only designs |
| `softmax-and-sampling`, `tokenization-bpe` | Good, but LLM-specific | Keep in AI and ML; link from `llm-how-they-work` |
