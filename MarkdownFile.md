**POONAWALLA FINCORP**

**Agentic AI Video Call–Based Onboarding**

_Video-Based Digital Loan Origination & Risk Assessment System_

**MASTER TECHNICAL ARCHITECTURE & IMPLEMENTATION DOCUMENTATION**

Classification: INTERNAL | Version 1.0 | April 2026

| Dimension | Detail |
| --- | --- |
| Document Owner | Architecture & AI Engineering Team |
| Problem Statement | Problem Statement 3 — Agentic AI Video Call-Based Onboarding |
| Product Name | Poonawalla Fincorp Loan Wizard |
| Scope | End-to-End Video Loan Origination Platform |
| Stack Coverage | Full-Stack: Frontend · Backend · AI/ML · Infra · Security · Compliance |
| Document Length | 30 Pages — Exhaustive Technical Plan |
| Review Status | Peer Reviewed by 6-Role Engineering Council |

# 1\. Executive Summary

Poonawalla Fincorp's Loan Wizard initiative represents a paradigm shift from form-based digital lending to a real-time, AI-orchestrated, video-first onboarding experience. Traditional BFSI onboarding suffers from 40-70% drop-off rates, operational KYC overhead, and susceptibility to identity fraud. This document defines the complete technical architecture, agentic AI stack, implementation roadmap, code quality standards, security posture, and audit framework for building the Video-Based Digital Loan Origination & Risk Assessment System.

The system orchestrates six intelligent agents — each owning a distinct responsibility — operating within a shared memory and event bus, forming a coherent agentic pipeline that takes a customer from a WhatsApp link click to a personalised, policy-validated loan offer within minutes.

| Metric | Baseline (Legacy) | Target (Agentic System) |
| --- | --- | --- |
| Onboarding Drop-off Rate | 45–70% | < 12% |
| KYC Completion Time | 2–5 business days | < 8 minutes |
| Manual Intervention Rate | 60% of cases | < 5% of cases |
| Fraud Detection Accuracy | Rule-based, ~60% | > 94% (ML + CV) |
| Loan Offer Generation Latency | 24–48 hours | < 90 seconds |
| Regulatory Audit Readiness | Manual compilation | Real-time, automated |
| System Concurrency | Limited (batch) | 10,000+ concurrent sessions |

# 2\. System Architecture Overview

## 2.1 High-Level Architecture Philosophy

The platform adopts a Domain-Driven, Event-Sourced Microservices Architecture with an Agentic AI Orchestration Layer sitting above the service mesh. Every domain boundary is explicitly modelled, every state change is an immutable event, and every AI decision is auditable and explainable.

### 2.1.1 Core Architectural Tenets

*   Agentic Decomposition: Each AI capability (STT, Vision, LLM, Risk, Offer) is an autonomous agent with its own tools, memory, and guardrails.
*   Event Sourcing: All state transitions are persisted as events, enabling full replay, audit, and temporal queries.
*   CQRS (Command Query Responsibility Segregation): Writes and reads are separated for scalability and eventual consistency.
*   Zero Trust Security: Every service-to-service call is mutually authenticated via mTLS; no implicit trust boundaries.
*   Policy-as-Code: Loan eligibility rules are expressed in Rego (Open Policy Agent), versioned, tested, and hot-reloadable.
*   Observability-First: Every layer emits structured logs, metrics, and traces (OpenTelemetry).

## 2.2 Macro System Layers

| Layer | Components | Technology |
| --- | --- | --- |
| Presentation | Customer Video UI, Agent Dashboard | React 18, WebRTC, Daily.co SDK |
| API Gateway | Rate limiting, Auth, Routing | Kong Gateway, OAuth2 / mTLS |
| Orchestration | Agentic pipeline controller | LangGraph, Temporal.io |
| Microservices | 12 bounded context services | Node.js, Python FastAPI, Go |
| AI/ML Layer | STT, CV, LLM, Risk, Offer models | Whisper, MediaPipe, GPT-4o, XGBoost |
| Data Layer | Transactional, Event store, Cache, Search | PostgreSQL, Kafka, Redis, Elasticsearch |
| Infra / Platform | Container orchestration, Service mesh | Kubernetes, Istio, Helm, ArgoCD |
| Observability | Metrics, Logs, Traces, Alerts | Prometheus, Loki, Jaeger, Grafana |
| Security | Secrets, Cert management, WAF | Vault, cert-manager, Cloudflare WAF |

# 3\. Agentic AI Stack Design

## 3.1 Multi-Agent Architecture

The system is built on a Supervisor–Specialist Agent pattern. A central Orchestrator Agent (powered by LangGraph stateful graphs) coordinates six specialist agents, each with defined tools, input schemas, output contracts, and failure policies. Agents communicate over an internal event bus; they share a persistent agent memory (Redis + PostgreSQL vector store) and can call each other's tools via registered MCP-compatible interfaces.

### 3.1.1 Agent Registry

| Agent ID | Name | Primary Responsibility | Model / Tool | SLA |
| --- | --- | --- | --- | --- |
| AGT-001 | Session Orchestrator | Lifecycle management, state machine, fallback routing | LangGraph + GPT-4o | < 200ms |
| AGT-002 | Video Capture Agent | WebRTC stream management, frame extraction, liveness check | MediaPipe FaceMesh | < 50ms/frame |
| AGT-003 | STT & NLU Agent | Audio transcription, intent extraction, consent detection | Whisper-large-v3 + spaCy | < 2s/chunk |
| AGT-004 | Computer Vision Agent | Age estimation, liveness verification, emotion/stress signals | DeepFace + FaceNet | < 500ms |
| AGT-005 | Data Fusion Agent | Form auto-fill, alternate data enrichment, bureau lookup | Python FastAPI + rule engine | < 3s |
| AGT-006 | Risk & LLM Agent | Contextual risk scoring, policy evaluation, classification | GPT-4o + XGBoost | < 5s |
| AGT-007 | Offer Engine Agent | Loan offer generation, personalisation, EMI calculation | Python + rule DSL | < 2s |
| AGT-008 | Audit & Logger Agent | Event capture, consent trail, regulatory archive | Kafka + S3 + Elasticsearch | < 100ms |

## 3.2 LangGraph Workflow State Machine

The orchestration layer uses LangGraph to model the loan onboarding as a directed, stateful graph. Each node is an agent action; edges carry typed payloads. The graph supports conditional branching (fraud detected → reject path), parallel fan-out (risk scoring + bureau pull simultaneously), and human-in-the-loop interruption for edge cases.

### 3.2.1 Graph Node Definitions

*   START → session\_init: Validate campaign token, create session UUID, emit SessionCreated event
*   session\_init → video\_capture: Establish WebRTC peer connection, begin frame buffering
*   video\_capture → \[stt\_capture, cv\_analysis\]: Parallel fork — audio to STT agent, frames to CV agent
*   stt\_capture → consent\_validator: Check for explicit verbal consent keywords
*   cv\_analysis → age\_validator: Compare estimated age vs declared age; flag if delta > 5 years
*   consent\_validator + age\_validator → data\_fusion: Merge all extracted signals
*   data\_fusion → bureau\_enrichment: Pull CIBIL, internal bureau data asynchronously
*   bureau\_enrichment → risk\_scoring: Run XGBoost + LLM classification in parallel
*   risk\_scoring → offer\_generation (if eligible) OR → rejection\_handler (if not)
*   offer\_generation → audit\_commit: Persist offer, decisions, transcript, video ref
*   audit\_commit → END: Deliver offer payload to customer UI

## 3.3 Tool Registry & MCP Integration

Each agent exposes tools conforming to the Model Context Protocol (MCP) specification, enabling hot-swappable tool bindings and cross-agent tool calls without hardcoded dependencies. The tool registry is stored in a PostgreSQL catalog with versioning support.

| Tool Name | Owner Agent | Input | Output | Timeout |
| --- | --- | --- | --- | --- |
| extract_audio_chunk | AGT-003 | WebRTC audio buffer (PCM) | Transcript string + confidence | 3s |
| detect_verbal_consent | AGT-003 | Transcript string | ConsentResult {found, phrases, timestamp} | 500ms |
| estimate_age_from_frame | AGT-004 | JPEG frame bytes | AgeEstimate {age, confidence, bbox} | 800ms |
| liveness_check | AGT-004 | Frame sequence (5 frames) | LivenessScore {score, is_live} | 1s |
| pull_bureau_data | AGT-005 | PAN + DOB + name | BureauRecord {cibil_score, dpd_history} | 5s |
| compute_risk_score | AGT-006 | CustomerProfile JSON | RiskBand {band, score, features} | 2s |
| classify_customer | AGT-006 | Transcript + RiskBand | Persona {type, confidence, flags} | 3s |
| generate_offer | AGT-007 | EligibilityPayload | LoanOffer {amount, rate, tenure, emi} | 2s |
| log_event | AGT-008 | AuditEvent JSON | AuditReceipt {id, ts, checksum} | 100ms |

# 4\. Technology Stack — Detailed Selection & Justification

## 4.1 Frontend Stack

| Component | Technology | Version | Justification |
| --- | --- | --- | --- |
| UI Framework | React | 18.3 | Concurrent rendering, Suspense for streaming AI responses |
| Video SDK | Daily.co / Twilio Video | ≥ 0.18 | WebRTC abstraction, TURN/STUN built-in, India PoP |
| State Management | Zustand + React Query | Latest | Lightweight, async-friendly, DevTools support |
| Styling | Tailwind CSS + shadcn/ui | 3.x | Design system consistency, zero runtime CSS |
| Bundler | Vite | 5.x | Sub-second HMR, tree-shaking, ESM-first |
| E2E Tests | Playwright | 1.44 | Cross-browser, visual regression, API mocking |
| Accessibility | axe-core + ARIA | Latest | WCAG 2.1 AA compliance mandatory for BFSI |

## 4.2 Backend Microservices Stack

| Service Domain | Runtime | Framework | Rationale |
| --- | --- | --- | --- |
| API Gateway | Go | Kong + custom plugins | High throughput, minimal latency, Lua plugin ecosystem |
| Session Service | Node.js | Fastify 4 | Event-loop model ideal for WS/WebRTC signalling |
| STT Pipeline | Python 3.12 | FastAPI + Celery | Native ML library ecosystem, async task queuing |
| CV Pipeline | Python 3.12 | FastAPI + Ray Serve | GPU-optimised inference, horizontal scale |
| Data Fusion | Node.js | NestJS | Typed DI, guards, interceptors for complex business logic |
| Risk Engine | Python 3.12 | FastAPI + MLflow | MLflow model registry, experiment tracking |
| LLM Gateway | Node.js | Fastify + LangChain | Streaming SSE, tool call handling |
| Offer Engine | Python 3.12 | FastAPI | Numerical precision, pandas for EMI schedules |
| Audit Service | Go | Fiber | High-throughput log ingestion, sub-ms event writing |
| Notification | Node.js | Bull + SES/SMS | Queue-based delivery, retry semantics |

## 4.3 AI/ML Model Inventory

| Model | Task | Hosting | Latency p95 | Accuracy / Metric |
| --- | --- | --- | --- | --- |
| Whisper-large-v3 | Speech-to-Text (Hindi + English) | Self-hosted GPU (A10G) | 1.8s / 30s chunk | WER < 8% |
| DeepFace (ArcFace backbone) | Age Estimation from video frame | Self-hosted GPU | 320ms | MAE < 3.2 years |
| MediaPipe FaceMesh | Liveness detection, face tracking | On-device (WASM) + server | 40ms | FP rate < 0.1% |
| XGBoost (custom trained) | Credit risk scoring | MLflow Serving | 85ms | AUC-ROC > 0.89 |
| GPT-4o (via API) | Contextual classification, NLU | OpenAI API (Azure) | 1.5–4s | F1 > 0.91 on classification |
| sentence-transformers | Semantic search, consent match | Self-hosted | 45ms | cosine sim > 0.85 threshold |
| Isolation Forest | Anomaly / fraud signal detection | Self-hosted | 30ms | Precision > 0.88 |

## 4.4 Data Infrastructure

| Store | Technology | Use Case | Scaling Strategy |
| --- | --- | --- | --- |
| Primary OLTP | PostgreSQL 16 (RDS) | Customer data, sessions, offers | Read replicas, connection pooling (PgBouncer) |
| Event Store | Apache Kafka 3.7 | All domain events, audit trail | Partitioned by customer_id, 30-day retention |
| Cache Layer | Redis 7 Cluster | Session state, rate limits, bureau cache | Cluster mode, TTL-based eviction |
| Vector Store | pgvector (PostgreSQL) | Embedding search for consent phrases | HNSW index, cosine distance |
| Object Store | AWS S3 (WORM) | Video recordings, transcripts, docs | Immutable bucket, lifecycle to Glacier |
| Search | Elasticsearch 8 | Audit log search, offer history | Shard by date index, ILM policies |
| Time Series | Prometheus TSDB | System metrics, ML model metrics | Remote write to Thanos for long-term |

# 5\. Detailed Component Design

## 5.1 Video Call Infrastructure

The video layer is built on WebRTC with Daily.co as the managed media server, providing TURN/STUN relay, recording, and bandwidth adaptation. The architecture supports 720p video at 30fps minimum, with adaptive bitrate (ABR) scaling down to 360p under poor network conditions. All streams are encrypted with DTLS-SRTP.

### 5.1.1 WebRTC Session Flow

1.  Customer clicks campaign link → Frontend loads React SPA with embedded Daily.co room URL.
2.  Session Service generates a signed, time-limited JWT room token (valid for 15 minutes only).
3.  Frontend joins Daily.co room; audio and video tracks are enabled.
4.  Server-side recording begins simultaneously via Daily.co recording API (stored to S3 via pre-signed URL).
5.  Frame extractor runs on the server every 2 seconds, pulling I-frames from the recording stream for CV analysis.
6.  Audio is chunked into 30-second PCM segments and pushed to the STT queue (Celery + Redis broker).
7.  Geo-location is captured via browser Geolocation API and IP-based fallback (MaxMind GeoIP2).
8.  Session metadata (device fingerprint, user-agent, screen resolution, timestamp) is recorded.

### 5.1.2 Liveness & Anti-Spoofing

*   Challenge-response liveness: Customer prompted to blink, turn head, or smile at random intervals.
*   Passive liveness: MediaPipe FaceMesh tracks micro-expressions and 3D head pose.
*   Anti-replay: Frame hash sequences are compared against known deepfake artifacts using a custom CNN classifier.
*   Screen capture detection: Browser permission checks and media track metadata verify real camera usage.

## 5.2 Speech-to-Text (STT) Pipeline

The STT pipeline uses OpenAI Whisper-large-v3, fine-tuned on a domain-specific corpus of BFSI customer interactions in Hindi, English, and Hinglish. The fine-tuning dataset includes 8,000 hours of annotated financial conversation audio.

### 5.2.1 STT Architecture

*   Audio chunks (30s PCM WAV) are enqueued to a Celery task queue backed by Redis Streams.
*   Worker pool of 8 GPU-backed workers (A10G) process chunks in parallel.
*   Output: Whisper JSON with word-level timestamps, language detection, and confidence scores.
*   Hinglish code-switching is handled via a LanguageDetector pre-processor that segments audio by language before passing to Whisper.

### 5.2.2 NLU Post-Processing Layer

Raw transcripts are enriched by a spaCy + custom NER pipeline that extracts:

*   PERSON entities (customer name confirmation)
*   MONEY entities (income declaration, loan amount mentioned)
*   ORG entities (employer name)
*   DATE entities (date of birth confirmation, employment start date)
*   CONSENT\_PHRASE entities (custom entity type — detected via regex + semantic similarity)

| Consent Detection Logic: Explicit verbal consent is detected using a two-stage approach: (1) regex patterns matching phrases like "I agree", "main maan ta hoon", "haan, main consent deta hoon"; (2) sentence-transformers cosine similarity against a curated consent phrase library (threshold > 0.85). Both signals must fire for consent to be marked as captured. |
| --- |

## 5.3 Computer Vision Age Estimation Module

The CV pipeline runs DeepFace with the ArcFace backbone for age estimation. The model is calibrated for Indian demographic distributions using a proprietary dataset of 50,000 labeled face images across age groups.

### 5.3.1 Processing Pipeline

1.  Frame arrives as JPEG bytes from the frame extractor.
2.  Face detection using MTCNN (Multi-task Cascaded CNN) — returns bounding box and facial landmarks.
3.  Face alignment using affine transformation to canonical 112x112 pose.
4.  ArcFace feature embedding (512-dim) extracted.
5.  Age estimation regression head outputs estimated age with 95% confidence interval.
6.  Five frames are averaged to produce a stable estimate.
7.  Result compared against declared DOB — if delta > 5 years, a FraudSignal event is emitted.

## 5.4 Data Fusion & Auto-Fill Engine

The Data Fusion Agent aggregates all extracted signals from STT, CV, geo-location, and session metadata, then auto-populates the loan application form fields. This eliminates manual data entry and reduces form abandonment.

| Field | Source Signal | Confidence Threshold | Fallback |
| --- | --- | --- | --- |
| Customer Name | STT NER + PAN card (OCR if uploaded) | > 0.90 | Prompt re-entry |
| Date of Birth | STT date entity + CV age cross-check | > 0.85 | Manual input |
| Employer Name | STT ORG entity + LinkedIn enrichment API | > 0.80 | Manual input |
| Monthly Income | STT MONEY entity + bank statement parse | > 0.88 | Manual input |
| Loan Purpose | STT intent classifier (5-class) | > 0.92 | Dropdown selection |
| Loan Amount | STT MONEY entity + propensity model | > 0.85 | Manual input |
| City / Location | Geo-location API + IP geolocation | > 0.95 | Manual input |
| Verbal Consent | STT consent detector | > 0.95 (both stages) | Re-ask customer |

# 6\. LLM Integration & Intelligence Layer

## 6.1 LLM Architecture

The LLM layer is accessed via the Risk & LLM Agent (AGT-006) and routes through an internal LLM Gateway service. This gateway manages model routing, prompt versioning, cost tracking, rate limiting, output validation, and fallback to a smaller model under load. GPT-4o (via Azure OpenAI) is the primary model; Claude 3.5 Sonnet is the fallback.

## 6.2 Prompt Engineering Strategy

All prompts are versioned in a Prompt Registry (PostgreSQL table + Git) and are evaluated against a golden test set before deployment. Prompts use a structured chain-of-thought pattern with explicit output schemas.

### 6.2.1 Customer Classification Prompt Template

| System Prompt (v2.3): You are a financial risk classification assistant for an NBFC. You will receive a structured customer data payload including transcript excerpt, extracted entities, age estimate, geo-location, CIBIL score, and session metadata. Your task is to: (1) Classify the customer into a risk band [LOW, MEDIUM, HIGH, REJECT]; (2) Assign a persona type [SALARIED_URBAN, SALARIED_RURAL, SELF_EMPLOYED, GIG_WORKER, STUDENT, RETIREE]; (3) Flag any anomalies or inconsistencies with specific codes; (4) Output ONLY a valid JSON object matching the schema provided. Do not hallucinate data. If confidence is below 0.75, set uncertain=true. |
| --- |

### 6.2.2 Output Schema Validation

All LLM outputs are validated against Pydantic schemas before being passed downstream. Invalid outputs trigger a retry with temperature reduction (T=0.2 → T=0.0). Persistent failures fall back to deterministic rule-based classification.

| LLM Task | Input Tokens (avg) | Output Tokens (avg) | Temperature | Validation |
| --- | --- | --- | --- | --- |
| Customer Classification | 1,200 | 350 | 0.2 | Pydantic + JSON Schema |
| Fraud Signal Explanation | 800 | 200 | 0.1 | Text safety + length check |
| Offer Personalisation Text | 600 | 300 | 0.4 | PII scrub + tone check |
| Rejection Reason Generation | 700 | 250 | 0.1 | Compliance keyword check |
| Consent Transcript Summary | 1,500 | 400 | 0.0 | Fact consistency check |

## 6.3 Guardrails & Safety Layer

The LLM gateway applies a multi-layer guardrail stack to all inputs and outputs:

*   Input PII masking: Names, PAN, Aadhaar, phone numbers are masked before sending to external APIs.
*   Prompt injection detection: Input transcript is screened for injection patterns before inclusion in prompts.
*   Output toxicity filter: All generated text passes through a toxicity classifier (detoxify library).
*   Hallucination check: Numeric claims in LLM output (scores, amounts) are cross-validated against source data.
*   Cost guard: Per-session token budget enforced; requests exceeding 8,000 tokens are chunked.

## 6.4 Agentic Memory Architecture

Agent memory is implemented as a three-tier structure:

*   In-context memory: The current session state is passed as a structured JSON block in every LLM prompt (session window ≤ 12,000 tokens).
*   Short-term memory: Redis hash stores agent scratchpad keyed by session\_id (TTL: 30 minutes).
*   Long-term memory: PostgreSQL + pgvector stores customer embeddings and decision history for repeat customer recognition and personalisation.

# 7\. Risk Assessment & Scoring Engine

## 7.1 Risk Model Architecture

The risk engine combines deterministic policy rules with ML-based scoring in a two-stage pipeline. Policy rules are evaluated first (hard filters); ML scoring provides a continuous risk gradient within the eligible population.

## 7.2 Feature Engineering

| Feature Group | Features | Source |
| --- | --- | --- |
| Credit History | CIBIL score, DPD 30/60/90, number of inquiries, credit age | Bureau API |
| Identity Signals | Age estimate delta, geo-mismatch flag, liveness score, device trust score | CV Agent + Session |
| Conversational | Consent confidence, hesitation score (pause detection), correction count | STT Agent |
| Behavioural | Time to complete, drop-and-resume count, form correction frequency | Session Service |
| Alternate Data | UPI transaction frequency, GST compliance (self-employed), social signals | External APIs |
| Policy | Age band, location tier, loan product type, employment category | Config Service |

## 7.3 XGBoost Risk Model

### 7.3.1 Model Training Pipeline

*   Training data: 2.4M historical loan applications (18 months, anonymised, SMOTE-balanced for rare defaults).
*   Feature count: 87 features across 6 feature groups (see above).
*   Cross-validation: 5-fold stratified CV, time-aware split to prevent leakage.
*   Hyperparameter tuning: Optuna with TPE sampler, 500 trials.
*   Model monitoring: PSI (Population Stability Index) computed weekly; drift > 0.2 triggers retraining alert.

### 7.3.2 Risk Band Thresholds

| Risk Band | Score Range | Recommended Action | Human Review Required |
| --- | --- | --- | --- |
| LOW | 0.00 – 0.25 | Auto-approve, best rate tier | No |
| MEDIUM-LOW | 0.25 – 0.45 | Approve with standard conditions | No |
| MEDIUM | 0.45 – 0.65 | Approve with enhanced monitoring | Optional (random 10%) |
| MEDIUM-HIGH | 0.65 – 0.80 | Conditional — additional docs required | Yes |
| HIGH | 0.80 – 0.92 | Decline with reason code | Yes (appeal path) |
| REJECT | > 0.92 or policy block | Hard reject | No (regulatory compliance) |

## 7.4 Fraud Detection Signals

| Signal | Detection Method | Severity | Action |
| --- | --- | --- | --- |
| Age inconsistency (>5y delta) | CV age vs declared DOB | HIGH | Escalate + flag |
| Location mismatch | Geo vs declared city | MEDIUM | Log + additional verification |
| Liveness failure | MediaPipe + challenge-response | CRITICAL | Terminate session |
| Consent not captured | STT consent detector | CRITICAL | Block offer generation |
| Multiple identity attempts | Session fingerprint dedup | HIGH | Block + alert |
| VPN / proxy detected | IP intelligence | MEDIUM | Log + geo-lock check |
| Deepfake indicators | Anti-replay CNN classifier | CRITICAL | Terminate + report |
| Rapid form completion (<30s) | Behavioural analytics | LOW | Flag for review |

# 8\. Loan Offer Generation Engine

## 8.1 Offer Generation Logic

Offer generation is a deterministic, policy-constrained process driven by the Offer Engine Agent (AGT-007). The LLM provides persona context and personalisation text; all financial calculations (rates, EMI, tenure) are computed by deterministic Python functions with 6-decimal precision using the Decimal library (no floating-point ambiguity).

## 8.2 Offer Construction Pipeline

1.  Load customer eligibility payload: risk band, income, CIBIL, employment type, loan purpose.
2.  Fetch applicable product configurations from the Policy Engine (OPA / Rego).
3.  Compute eligible loan amounts per product (min/max) using affordability ratios (FOIR ≤ 0.55).
4.  Determine rate tier from risk band + CIBIL score matrix.
5.  Calculate EMI schedules for 2–3 tenure options using exact reducing balance formula.
6.  Rank offers by customer propensity model (likelihood to accept).
7.  Generate personalised offer description text via LLM (GPT-4o, T=0.4).
8.  Validate final offer JSON against schema; sign with HMAC-SHA256 using offer\_signing\_key.
9.  Emit OfferGenerated event to Kafka; write to PostgreSQL offers table; deliver to UI.

## 8.3 EMI Calculation

| Formula: EMI = P × r × (1+r)^n / ((1+r)^n - 1) where P = Principal, r = Monthly interest rate (annual_rate / 12 / 100), n = Number of monthly instalments. All calculations use Python Decimal with 6 decimal places and ROUND_HALF_UP. |
| --- |

## 8.4 Offer Schema

| Field | Type | Description | Example |
| --- | --- | --- | --- |
| offer_id | UUID v4 | Globally unique offer identifier | a3f2-... |
| session_id | UUID v4 | Parent session reference | b7c1-... |
| product_code | string | Internal loan product code | PL_SALARIED_001 |
| eligible_amount | Decimal | Maximum sanctioned amount (INR) | 500000.000000 |
| interest_rate_pa | Decimal | Annual interest rate % | 13.500000 |
| tenure_options | array | Available repayment periods (months) | [12, 24, 36] |
| emi_options | array | EMI per tenure option (INR) | [47,068, 25,228, 18,003] |
| processing_fee | Decimal | One-time processing fee % | 2.000000 |
| offer_valid_until | ISO8601 datetime | Offer expiry timestamp | 2026-04-24T10:00:00Z |
| personalisation_text | string | LLM-generated offer description | Based on your... |
| offer_signature | string | HMAC-SHA256 integrity signature | sha256:abc... |

# 9\. Security Architecture & Regulatory Compliance

## 9.1 Security Framework

The security posture is aligned with the RBI Master Direction on Digital Lending (2022), SEBI cybersecurity guidelines, DPDP Act 2023, and ISO/IEC 27001:2022. Security is implemented as a cross-cutting concern, not an afterthought.

## 9.2 Zero Trust Network Architecture

*   All inter-service communication uses mutual TLS (mTLS) enforced by Istio service mesh.
*   Service identities are issued by cert-manager with SPIFFE/SPIRE, rotated every 24 hours.
*   No service has implicit trust — every request carries a signed JWT with service identity claim.
*   Network policies (Kubernetes) allow only explicit ingress/egress per service.

## 9.3 Data Security & Privacy

| Data Category | Classification | At-Rest Encryption | In-Transit | Retention |
| --- | --- | --- | --- | --- |
| Video recordings | Highly Sensitive | AES-256 (AWS SSE-KMS) | TLS 1.3 + DTLS-SRTP | 7 years (WORM) |
| STT transcripts | Sensitive | AES-256 (KMS) | TLS 1.3 | 7 years |
| PAN / Aadhaar | PII — Tokenised | Tokenised (Vault) | TLS 1.3 | 7 years |
| CIBIL scores | Financial | AES-256 | TLS 1.3 | 3 years |
| Loan offers | Confidential | AES-256 | TLS 1.3 | 7 years |
| Geo-location | Sensitive | AES-256 | TLS 1.3 | 2 years |
| Session metadata | Internal | AES-256 | TLS 1.3 | 1 year |
| Audit logs | Regulatory | AES-256 (WORM) | TLS 1.3 | 10 years |

## 9.4 KYC & Regulatory Compliance

### 9.4.1 RBI Digital Lending Guidelines Compliance

*   V-CIP (Video-based Customer Identification Process): Video interaction constitutes a valid V-CIP per RBI Master Direction on KYC (Jan 2020 updated 2022). The system captures live video with geo-tag, timestamp, and customer-stated consent.
*   Consent architecture: Three-layer consent — (1) digital consent at link click (T&C + privacy policy), (2) verbal consent captured via STT (auditable), (3) e-sign confirmation post-offer.
*   Cooling-off period: 3-day look-in period for personal loans ≤ ₹50,000 is enforced at the offer delivery layer.
*   Annual Percentage Rate (APR) disclosure: Full cost of credit disclosed in the offer including processing fees, insurance, and any ancillary charges.
*   Grievance mechanism: GRM officer contact is embedded in offer delivery notification.

### 9.4.2 DPDP Act 2023 Compliance

*   Data Principal rights: Customer can request data deletion or access via self-service portal within 72 hours.
*   Consent management: Granular consent for each data processing purpose, stored in an immutable consent ledger.
*   Data minimisation: Only data strictly necessary for credit assessment is captured and retained.
*   Cross-border transfer: No customer data is transferred outside India; OpenAI API calls use PII-masked payloads only.

## 9.5 Secret Management

HashiCorp Vault (Enterprise) is used for all secret management. Dynamic secrets are generated per-service with lease TTLs. Database credentials, API keys, and signing keys are never stored in code, environment files, or container images.

| Secret Type | Vault Path | TTL | Rotation |
| --- | --- | --- | --- |
| DB credentials | database/creds/app-role | 1 hour | Automatic (Vault dynamic) |
| OpenAI API key | secret/ai/openai | — | Manual + alert on expiry |
| Bureau API credentials | secret/bureau/cibil | — | Quarterly rotation |
| Offer signing key | transit/offer-sign | N/A | Key version rotation monthly |
| JWT signing key (RS256) | pki/issue/jwt-signer | 24h | Automatic (cert-manager) |
| Kafka SASL credentials | secret/kafka/sasl | — | Monthly rotation |

# 10\. API Design & Contracts

## 10.1 API Principles

*   REST + WebSocket hybrid: REST for synchronous request-response; WebSocket for real-time session events and streaming STT output.
*   OpenAPI 3.1 specifications for all REST endpoints, generated from code annotations.
*   Versioning: URI-based (/v1/, /v2/) with 12-month sunset policy.
*   Idempotency: POST endpoints accept Idempotency-Key header; duplicate detection via Redis.
*   Pagination: Cursor-based for all list endpoints (no offset pagination).

## 10.2 Core API Endpoints

| Method | Path | Service | Auth | Description |
| --- | --- | --- | --- | --- |
| POST | /v1/sessions | Session Service | Campaign JWT | Create a new onboarding session |
| GET | /v1/sessions/{id} | Session Service | Session JWT | Get session state |
| POST | /v1/sessions/{id}/events | Session Service | Session JWT | Emit a client-side event |
| WS | /v1/sessions/{id}/ws | Session Service | Session JWT | Real-time bidirectional channel |
| POST | /v1/stt/transcribe | STT Service | Internal mTLS | Submit audio chunk for transcription |
| POST | /v1/cv/analyze-frame | CV Service | Internal mTLS | Submit frame for age estimation |
| POST | /v1/risk/score | Risk Engine | Internal mTLS | Compute risk score for customer profile |
| POST | /v1/offers/generate | Offer Engine | Internal mTLS | Generate personalised loan offer |
| GET | /v1/offers/{id} | Offer Engine | Session JWT | Retrieve offer by ID |
| POST | /v1/consent/capture | Consent Service | Session JWT | Record consent event |
| GET | /v1/audit/{session_id} | Audit Service | Admin JWT | Retrieve full audit trail |

## 10.3 WebSocket Event Protocol

Real-time session events flow over a WebSocket connection using a typed event envelope:

| Event Envelope Schema: { "event_type": "STT_CHUNK_COMPLETE | CV_AGE_RESULT | CONSENT_CAPTURED | RISK_SCORE_READY | OFFER_GENERATED | FRAUD_SIGNAL | SESSION_ENDED", "session_id": "uuid", "timestamp": "ISO8601", "payload": { /* event-specific */ }, "seq": 42 } |
| --- |

## 10.4 Rate Limiting Strategy

| Endpoint Category | Rate Limit | Window | Burst | On Exceed |
| --- | --- | --- | --- | --- |
| Session creation (per campaign) | 1,000 rpm | 1 min | 50 | 429 + Retry-After |
| Audio chunk upload | 120 rpm per session | 1 min | 10 | 429 + backpressure |
| Frame analysis | 30 rpm per session | 1 min | 5 | 429 (drop frame) |
| Offer generation | 3 per session lifetime | N/A | 0 | 403 Forbidden |
| Admin audit access | 100 rpm per admin | 1 min | 20 | 429 + alert |

# 11\. Database Schema Design

## 11.1 Core PostgreSQL Schema (Key Tables)

### 11.1.1 sessions

| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| session_id | UUID | PK, NOT NULL | Session identifier |
| campaign_id | VARCHAR(64) | NOT NULL, FK campaigns | Source campaign |
| customer_id | UUID | NULLABLE, FK customers | Resolved customer (post-KYC) |
| status | ENUM | NOT NULL | INITIATED|ACTIVE|COMPLETED|FAILED|EXPIRED |
| daily_room_url | TEXT | ENCRYPTED | Daily.co room URL |
| geo_lat | DECIMAL(9,6) | NULLABLE | Customer geo latitude |
| geo_lng | DECIMAL(9,6) | NULLABLE | Customer geo longitude |
| ip_address | INET | NOT NULL | Client IP (masked for storage) |
| device_fingerprint | VARCHAR(128) | NOT NULL | Browser fingerprint hash |
| fraud_signals | JSONB | DEFAULT {} | Array of detected fraud signals |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT now() | Session start time |
| completed_at | TIMESTAMPTZ | NULLABLE | Session completion time |

### 11.1.2 offers

| Column | Type | Constraints | Description |
| --- | --- | --- | --- |
| offer_id | UUID | PK | Unique offer ID |
| session_id | UUID | FK sessions | Parent session |
| product_code | VARCHAR(64) | NOT NULL | Loan product code |
| eligible_amount | NUMERIC(15,6) | NOT NULL | Max eligible amount (INR) |
| interest_rate_pa | NUMERIC(8,6) | NOT NULL | Annual interest rate % |
| processing_fee_pct | NUMERIC(6,4) | NOT NULL | Processing fee % |
| tenure_options | INTEGER[] | NOT NULL | Available tenures (months) |
| emi_options | NUMERIC[] | NOT NULL | EMI per tenure option |
| risk_band | ENUM | NOT NULL | LOW|MEDIUM|HIGH|REJECT |
| offer_payload | JSONB | NOT NULL, ENCRYPTED | Full offer JSON |
| signature | VARCHAR(128) | NOT NULL | HMAC-SHA256 signature |
| valid_until | TIMESTAMPTZ | NOT NULL | Offer expiry |
| status | ENUM | NOT NULL | ACTIVE|ACCEPTED|EXPIRED|WITHDRAWN |

## 11.2 Kafka Topic Architecture

| Topic | Partitions | Retention | Key | Consumers |
| --- | --- | --- | --- | --- |
| session.events | 24 | 7 days | session_id | Audit Service, Analytics |
| stt.transcripts | 12 | 30 days | session_id | NLU Agent, Consent Service |
| cv.results | 12 | 7 days | session_id | Fraud Detector, Data Fusion |
| risk.scores | 6 | 30 days | customer_id | Offer Engine, Audit |
| offers.generated | 6 | 90 days | offer_id | Notification, Audit, Analytics |
| fraud.alerts | 6 | 365 days | session_id | Fraud Ops, Compliance, Audit |
| audit.events | 48 | 10 years | session_id | Audit Service (immutable store) |

# 12\. Infrastructure, DevOps & Deployment Architecture

## 12.1 Kubernetes Cluster Architecture

The platform runs on Amazon EKS (Elastic Kubernetes Service) across 3 Availability Zones in ap-south-1 (Mumbai) for data residency compliance. A second standby cluster in ap-south-2 (Hyderabad) provides disaster recovery with RPO ≤ 1 hour and RTO ≤ 15 minutes.

| Node Group | Instance Type | Min/Max Nodes | Purpose |
| --- | --- | --- | --- |
| System | m6i.xlarge | 3 / 3 | Kubernetes system components, Istio control plane |
| API / Services | m6i.2xlarge | 4 / 20 | Microservices, API gateway, Session service |
| GPU — STT | g5.2xlarge (A10G) | 2 / 8 | Whisper inference workers |
| GPU — CV | g5.xlarge (A10G) | 2 / 6 | DeepFace, MediaPipe inference |
| ML Serving | m6i.4xlarge | 2 / 10 | XGBoost, Isolation Forest serving |
| Data / Kafka | r6i.2xlarge | 3 / 3 | Kafka brokers (dedicated, static) |
| Monitoring | m6i.xlarge | 2 / 2 | Prometheus, Loki, Jaeger, Grafana |

## 12.2 CI/CD Pipeline

The CI/CD pipeline is implemented using GitHub Actions + ArgoCD (GitOps). Every merge to main triggers a full pipeline; production deploys require manual approval from 2 senior engineers.

1.  Code push → GitHub PR → Automated review assigned.
2.  GitHub Actions: lint (ESLint/ruff), type-check (TypeScript/mypy), unit tests (Jest/pytest), SAST (Semgrep).
3.  Docker build: multi-stage, minimal base images (distroless for Go, python:3.12-slim for Python).
4.  Container scan: Trivy for CVE scan; block if CRITICAL severity found.
5.  Integration tests: Deployed to ephemeral namespace (preview environment) using ArgoCD ApplicationSet.
6.  E2E tests: Playwright suite runs against preview environment.
7.  Performance tests: k6 load test runs for API endpoints above traffic thresholds.
8.  Merge to main → ArgoCD syncs to staging environment automatically.
9.  Staging smoke tests + manual QA sign-off → Production deploy with blue/green strategy.
10.  Production health checks → automatic rollback if error rate > 1% within 5 minutes.

## 12.3 Service Mesh Configuration (Istio)

*   Traffic management: VirtualService with weighted routing for canary deployments (10% → 25% → 50% → 100%).
*   Retry policies: 3 retries with exponential backoff for all inter-service calls.
*   Circuit breakers: Outlier detection with 5 consecutive 5xx → eject for 30 seconds.
*   mTLS: STRICT mode enforced cluster-wide; PeerAuthentication policies per namespace.
*   Observability: Automatic Prometheus metrics, Jaeger trace propagation, access logs to Loki.

## 12.4 Auto-Scaling Strategy

| Component | Scaling Trigger | Scale-Out Metric | Scale-In Delay |
| --- | --- | --- | --- |
| API pods | HPA (CPU + RPS) | CPU > 70% OR RPS > 500/pod | 5 minutes |
| STT workers | KEDA (Kafka lag) | Queue lag > 30 messages | 3 minutes |
| CV workers | KEDA (Kafka lag) | Queue lag > 20 frames | 3 minutes |
| GPU nodes | Cluster Autoscaler | Pending pods with GPU request | 10 minutes |
| Offer engine | HPA (CPU) | CPU > 60% | 5 minutes |

# 13\. Observability & Monitoring Framework

## 13.1 Three Pillars Implementation

| Pillar | Tool | Implementation | Retention |
| --- | --- | --- | --- |
| Metrics | Prometheus + Grafana | OpenTelemetry SDK in all services; custom metrics for AI agents | 13 months (Thanos) |
| Logs | Loki + Grafana | Structured JSON logs; correlation by trace_id and session_id | 90 days hot, 1 year cold |
| Traces | Jaeger + Tempo | W3C Trace Context propagation; 100% sampling for AI agent calls | 30 days |

## 13.2 Key SLI/SLO Definitions

| Service | SLI | SLO Target | Error Budget (30d) |
| --- | --- | --- | --- |
| Session Service | Session creation success rate | 99.9% | 43.8 min |
| STT Pipeline | Transcription accuracy (WER < 8%) | 98.5% | 10.8 hours |
| CV Pipeline | Age estimation within ±5 years | 97% | 21.6 hours |
| Risk Engine | Scoring latency p95 < 5s | 99.5% | 3.6 hours |
| Offer Engine | Offer generation success rate | 99.9% | 43.8 min |
| End-to-End Flow | Full onboarding completion (eligible) < 10 min | 95% | 36 hours |

## 13.3 AI Model Monitoring

*   Data drift: Evidently AI monitors feature distribution PSI weekly; alert if PSI > 0.2.
*   Concept drift: Weekly AUC-ROC evaluation on held-out labelled set; retrain trigger if AUC < 0.85.
*   Latency SLA: p50/p95/p99 latency tracked per model; alert if p95 exceeds 2× baseline.
*   LLM quality: LLM-as-Judge evaluation (separate GPT-4o call) rates 5% of classifications weekly.
*   Token cost: Per-session token cost tracked; budget alert if 7-day rolling average exceeds ₹2.50/session.

# 14\. Code Quality Standards & Engineering Practices

## 14.1 Quality Gates

All code must pass automated quality gates before merging. These gates are enforced in CI and cannot be bypassed without an explicit exception recorded in the PR.

| Gate | Tool | Threshold | Blocking? |
| --- | --- | --- | --- |
| Unit test coverage | Jest / pytest-cov | > 85% line coverage | Yes |
| Static analysis | ESLint / ruff / mypy | Zero errors | Yes |
| Security scan (SAST) | Semgrep + Bandit | No HIGH/CRITICAL findings | Yes |
| Dependency audit | npm audit / pip-audit | No CRITICAL CVEs | Yes |
| Complexity | radon / ESLint complexity | Cyclomatic complexity ≤ 10 | Warning |
| Duplication | SonarQube | Code duplication < 3% | Warning |
| Prompt regression | Custom eval harness | > 90% on golden test set | Yes (for LLM tasks) |
| API contract | Schemathesis / Dredd | All contract tests pass | Yes |

## 14.2 Coding Standards by Language

### 14.2.1 Python (AI/ML Services)

*   PEP 8 enforced via ruff; all functions type-annotated (mypy --strict).
*   Pydantic V2 for all data models; no raw dict passing between services.
*   Async-first: use asyncio / httpx for all I/O; no blocking calls in async context.
*   Exception hierarchy: all custom exceptions inherit from AppError with error\_code and context.
*   Docstrings: Google-style for all public functions; auto-generated API docs via mkdocstrings.

### 14.2.2 Node.js / TypeScript

*   TypeScript strict mode: noImplicitAny, strictNullChecks, exactOptionalPropertyTypes.
*   NestJS DI: all dependencies injected; no module-level singletons.
*   Zod for runtime validation of all external inputs; never trust raw request bodies.
*   No callbacks: async/await everywhere; explicit error handling with Result<T, E> pattern.
*   OpenAPI spec generated from NestJS decorators; spec is the source of truth.

### 14.2.3 Go (Gateway, Audit Service)

*   gofmt + golangci-lint enforced; zero linting errors.
*   Explicit error handling: no panic in production code paths.
*   Structured logging: zerolog with trace\_id and session\_id in every log entry.
*   HTTP handlers are thin wrappers; business logic lives in service layer with interface abstraction.

## 14.3 AI-Specific Code Quality

*   Prompt versioning: every prompt has a semver tag; deployed versions are immutable.
*   Determinism: all financial calculations use Decimal, never float.
*   Reproducibility: ML experiments tracked in MLflow with parameter hashing.
*   Model cards: every model has a model card documenting training data, fairness metrics, known limitations.
*   Fairness audit: models are evaluated for demographic parity across age, gender, and geography.

# 15\. Testing Strategy

## 15.1 Test Pyramid

| Layer | Type | Count Target | Tool | Run Frequency |
| --- | --- | --- | --- | --- |
| L1 | Unit tests | 2,500+ | Jest / pytest | Every commit |
| L2 | Integration tests | 400+ | pytest + testcontainers | Every PR |
| L3 | Contract tests | 120+ | Pact / Schemathesis | Every PR |
| L4 | E2E tests | 80+ | Playwright | Every staging deploy |
| L5 | Load tests | 15 scenarios | k6 | Weekly + pre-release |
| L6 | Chaos tests | 10 scenarios | Chaos Monkey / Litmus | Monthly |
| L7 | AI eval tests | 500+ golden samples | Custom eval harness | Weekly |
| L8 | Security pen test | OWASP Top 10 checklist | OWASP ZAP + manual | Quarterly |

## 15.2 AI Evaluation Framework

The AI evaluation framework runs automated tests against a curated golden dataset (500+ annotated customer interaction sessions). Each test compares agent output against expected output across multiple dimensions.

| Eval Dimension | Metric | Target | Golden Set Size |
| --- | --- | --- | --- |
| STT accuracy | Word Error Rate (WER) | < 8% | 200 audio samples |
| Consent detection | Precision / Recall | P > 0.95, R > 0.90 | 150 samples |
| Age estimation | Mean Absolute Error | < 3.5 years | 100 face sequences |
| Risk classification | AUC-ROC, F1 per band | AUC > 0.89 | 300 profiles |
| Offer accuracy | EMI calculation correctness | 100% exact | 200 scenarios |
| LLM classification | F1 weighted, hallucination rate | F1 > 0.91, Halluc < 2% | 500 transcripts |

# 16\. Audit Trail & Regulatory Logging

## 16.1 Audit Architecture

The Audit & Logger Agent (AGT-008) maintains an immutable, tamper-evident audit trail for every onboarding session. The audit system is designed to satisfy RBI inspection requirements, DPDP Data Principal access requests, and internal compliance reviews.

## 16.2 Audit Event Taxonomy

| Event Code | Description | Triggered By | Data Captured |
| --- | --- | --- | --- |
| AUD-001 | Session initiated | Session Service | campaign_id, IP, device, timestamp |
| AUD-002 | Digital consent recorded | Frontend | T&C version, timestamp, IP, session_id |
| AUD-003 | Video call started | Session Service | Daily.co room_id, recording_id |
| AUD-004 | Geo-location captured | Session Service | lat, lng, accuracy, source |
| AUD-005 | Liveness check result | CV Agent | score, is_live, challenge_type |
| AUD-006 | Age estimate result | CV Agent | estimated_age, confidence, delta_from_declared |
| AUD-007 | STT chunk processed | STT Agent | chunk_seq, transcript, confidence, language |
| AUD-008 | Verbal consent captured | STT Agent / Consent Service | phrase, confidence, timestamp_in_call |
| AUD-009 | Fraud signal emitted | Fraud Detector | signal_type, severity, evidence |
| AUD-010 | Bureau data retrieved | Data Fusion Agent | bureau, timestamp, score_band (not raw score) |
| AUD-011 | Risk score computed | Risk Engine | risk_band, score_bucket, model_version |
| AUD-012 | Offer generated | Offer Engine | offer_id, product_code, eligible_amount, rate |
| AUD-013 | Offer accepted | Customer action | offer_id, timestamp, e-sign reference |
| AUD-014 | Session completed | Session Service | final_status, duration_seconds |

## 16.3 Audit Integrity Mechanism

*   Every audit event is assigned a SHA-256 hash of its payload.
*   Events are chained: each event hash includes the hash of the previous event (blockchain-style Merkle chain per session).
*   Daily root hash is published to an immutable, append-only S3 bucket with object lock.
*   Monthly audit summaries are signed by the Compliance Officer private key and stored in Vault.
*   Read access to raw audit logs requires dual approval (4-eyes principle) via a PAM tool.

# 17\. Scalability, Reliability & Performance Engineering

## 17.1 Capacity Planning

| Load Scenario | Concurrent Sessions | RPS (API) | GPU Inference/s | Kafka EPS |
| --- | --- | --- | --- | --- |
| Normal (weekday) | 1,000 | 5,000 | STT: 30/s, CV: 60/s | 10,000 |
| Peak (campaign burst) | 5,000 | 25,000 | STT: 160/s, CV: 300/s | 50,000 |
| Stress (2× peak) | 10,000 | 50,000 | STT: 320/s, CV: 600/s | 100,000 |
| Black Friday / festive | 15,000 | 75,000 | STT: 480/s, CV: 900/s | 150,000 |

## 17.2 Bottleneck Analysis & Mitigations

| Bottleneck | Detection Method | Mitigation |
| --- | --- | --- |
| GPU saturation (STT/CV) | GPU utilisation > 85% | KEDA auto-scale GPU node group; async queue with priority |
| LLM API rate limits | HTTP 429 from OpenAI | Token bucket + multi-key rotation + Claude fallback |
| Database write contention | pg_stat_activity wait events | CQRS: write to Kafka first; async PG write via consumer |
| Bureau API latency | P95 > 5s | Parallel calls + 3s timeout + cache + graceful degradation |
| Kafka consumer lag | consumer_lag metric > 1000 | Increase partition count + add consumer replicas via KEDA |
| Network egress cost | AWS cost dashboard | PrivateLink for AWS services; CDN for static assets |

## 17.3 Disaster Recovery

*   Primary: ap-south-1 (Mumbai) — Active.
*   DR: ap-south-2 (Hyderabad) — Warm standby with 1-hour replication lag.
*   PostgreSQL: AWS RDS Multi-AZ + cross-region read replica (ap-south-2).
*   Kafka: MirrorMaker 2 replicating all topics to DR cluster (async, RPO ~2 minutes).
*   S3: Cross-region replication enabled for all regulated data buckets.
*   DNS failover: Route53 health checks with 60-second TTL; automatic failover to DR endpoint.
*   Runbook: DR failover drill conducted quarterly; target RTO ≤ 15 minutes for full traffic cut.

# 18\. Implementation Roadmap

## 18.1 Phased Delivery Plan

| Phase | Duration | Deliverables | Success Criteria |
| --- | --- | --- | --- |
| Phase 0: Foundation | 2 weeks | Infra provisioning (EKS, RDS, Kafka, Vault), CI/CD pipelines, base Helm charts, service mesh, developer onboarding | All base infra deployed; health checks green; all engineers can deploy to staging |
| Phase 1: Core Pipeline | 6 weeks | Session Service, WebRTC integration (Daily.co), STT pipeline (Whisper), basic CV (liveness only), consent capture, audit logging | E2E video session with transcript and consent captured; 95% uptime on staging |
| Phase 2: Intelligence Layer | 5 weeks | Age estimation model, Data Fusion Agent, LLM Gateway, customer classification, XGBoost risk scoring, bureau integration (sandbox) | Risk score generated for 100% of completed test sessions; classification F1 > 0.88 |
| Phase 3: Offer Engine | 4 weeks | Offer generation, policy engine (OPA), EMI calculator, offer delivery UI, e-sign integration, notification service | End-to-end offer generated and delivered in < 10 min for 95% of test sessions |
| Phase 4: Hardening | 4 weeks | Security pen test + remediation, load testing (10K concurrent), compliance review (RBI V-CIP), fraud model tuning, DPDP audit | All security findings resolved; load test passed; compliance sign-off obtained |
| Phase 5: Pilot Launch | 3 weeks | Canary rollout (5% traffic), real bureau integration, monitoring dashboards, runbook completion, on-call setup | Pilot SLOs met; < 3 P1 incidents; NPS > 40 from pilot cohort |
| Phase 6: Scale & Optimise | Ongoing | Model retraining pipeline, A/B testing framework, cost optimisation, feature flag rollout, partner integrations | Full traffic rollout; ongoing SLO compliance; model drift < PSI 0.15 |

## 18.2 Team Structure (6-Role Engineering Council)

| Role | Headcount | Responsibilities | Tools / Focus |
| --- | --- | --- | --- |
| Principal Architect | 1 | System design, ADRs, cross-domain decisions, security architecture | ArchiMate, C4 model, ADR templates |
| AI/ML Engineer | 2 | Model training, evaluation, deployment, LLM integration, prompt engineering | PyTorch, MLflow, LangChain, LangGraph |
| Backend Engineer | 3 | Microservices, API design, Kafka integration, database schema | Node.js, Python, Go, PostgreSQL |
| Frontend / WebRTC Engineer | 1 | Customer-facing UI, Daily.co integration, WebRTC, accessibility | React, TypeScript, Daily.co SDK |
| DevOps / Platform Engineer | 2 | EKS, Helm, ArgoCD, Istio, monitoring, CI/CD, Vault | Terraform, Helm, Prometheus, Grafana |
| QA / Compliance Engineer | 1 | Test strategy, automation, security testing, compliance audit, AI evals | Playwright, k6, Semgrep, OWASP ZAP |

# 19\. Project Risk Management

## 19.1 Risk Register

| Risk ID | Risk Description | Probability | Impact | Mitigation |
| --- | --- | --- | --- | --- |
| RISK-001 | Bureau API (CIBIL) integration delays | HIGH | HIGH | Use sandbox from Day 1; parallel integration; graceful degradation |
| RISK-002 | RBI V-CIP compliance rejection | MEDIUM | CRITICAL | Early CISO + legal review; RBI sandbox testing; external audit |
| RISK-003 | Whisper accuracy inadequate for rural accents | MEDIUM | HIGH | Accent-specific fine-tuning dataset; human review fallback for low confidence |
| RISK-004 | GPU resource cost overrun | MEDIUM | MEDIUM | Spot instances; batching; caching; model quantisation (INT8) |
| RISK-005 | LLM output hallucination in production | LOW | HIGH | Deterministic validation layer; LLM-as-judge monitoring; schema enforcement |
| RISK-006 | Customer drop-off due to video call friction | MEDIUM | MEDIUM | UX research; progressive disclosure; mobile-first low-bandwidth mode |
| RISK-007 | Deepfake / identity fraud at scale | LOW | CRITICAL | Multi-signal fraud detection; human review queue; IP intelligence |
| RISK-008 | DPDP Act compliance gap | LOW | HIGH | DPO-led assessment; consent ledger; data minimisation audit |

# 20\. Research Foundation & Technology References

## 20.1 Academic & Industry Research

*   Whisper: Radford et al. (2022) — "Robust Speech Recognition via Large-Scale Weak Supervision." OpenAI Technical Report.
*   ArcFace: Deng et al. (2019) — "ArcFace: Additive Angular Margin Loss for Deep Face Recognition." CVPR 2019.
*   LangGraph: Harrison Chase et al. (2024) — LangGraph stateful agent orchestration framework. LangChain Inc.
*   XGBoost: Chen & Guestrin (2016) — "XGBoost: A Scalable Tree Boosting System." KDD 2016.
*   DeepFace: Serengil & Ozpinar (2021) — "HyperExtended LightFace." IEEE 2021.
*   RBI Master Direction on KYC (Jan 2020, updated 2022) — Defines V-CIP requirements for digital lenders.
*   RBI Master Direction on Digital Lending (2022) — Governs digital loan origination, consent, and grievance.
*   DPDP Act 2023 — Digital Personal Data Protection Act, Government of India.
*   OWASP ASVS 4.0 — Application Security Verification Standard for BFSI compliance.
*   ISO/IEC 27001:2022 — Information security management system standard.

## 20.2 Technology Documentation References

*   Daily.co WebRTC SDK: https://docs.daily.co — Video call infrastructure, recording, TURN relay.
*   LangGraph Documentation: https://langchain-ai.github.io/langgraph — Agent graph orchestration.
*   Temporal.io: https://docs.temporal.io — Durable workflow orchestration for long-running processes.
*   Open Policy Agent (OPA): https://www.openpolicyagent.org — Policy-as-code for eligibility rules.
*   MLflow: https://mlflow.org — ML experiment tracking and model registry.
*   Evidently AI: https://docs.evidentlyai.com — ML model monitoring and data drift detection.
*   HashiCorp Vault: https://developer.hashicorp.com/vault — Secret management and encryption.
*   Apache Kafka: https://kafka.apache.org/documentation — Event streaming backbone.
*   Istio Service Mesh: https://istio.io/docs — mTLS, traffic management, observability.

**— END OF DOCUMENT —**

_Poonawalla Fincorp | Agentic AI Onboarding | Master Architecture Document v1.0 | April 2026_