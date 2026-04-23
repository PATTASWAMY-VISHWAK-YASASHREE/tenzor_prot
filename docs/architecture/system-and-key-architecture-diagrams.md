# System and Key Architecture Diagrams

This document provides Mermaid diagrams for the most important architecture views of the Loan Wizard platform.

Source baseline: `s` and `MarkdownFile.md`.

## PPT View: Pitch Deck Theme (Vibrant)

Use this version for pitch decks where the focus is narrative, differentiation, and business impact.

```mermaid
%%{init: {'theme':'base','flowchart': {'curve':'basis'}, 'themeVariables': {
'background':'#FFFFFF',
'primaryColor':'#FFFFFF',
'primaryTextColor':'#0F172A',
'lineColor':'#475569',
'fontFamily':'Segoe UI',
'fontSize':'16px'
}}}%%
flowchart LR
  subgraph L1["01 — CUSTOMER EXPERIENCE"]
    C([👤 Customer Intent])
    E[/📹 Smart Video Journey<br/>Guided onboarding/]
  end

  subgraph L2["02 — AI DECISION LAYER"]
    A{{🧠 AI Intelligence Core}}
    Q{🛡 Risk + Policy Check}
  end

  subgraph L3["03 — BUSINESS OUTPUT"]
    O[[💼 Personalized Loan Offer]]
    X([💸 Fast Approval & Disbursal])
  end

  subgraph L4["04 — TRUST & ENGAGEMENT ENABLERS"]
    D[(📊 Data Signals<br/>Bureau + Internal)]
    G{{📘 Governance + Audit}}
    N[/📣 Omnichannel Engagement<br/>SMS • Email • WhatsApp/]
  end

  subgraph L5["PITCH VALUE HIGHLIGHTS"]
    direction TB
    V1>⚡ Onboarding in minutes]
    V2>📉 Lower drop-off rate]
    V3>📈 Higher conversion lift]
  end

  C ==> E ==> A ==> Q
  Q -->|Eligible| O ==> X
  Q -.->|Manual review| G
  D --> A
  A --> G
  O --> N
  X --> N

  X --> V1
  Q --> V2
  O --> V3

  classDef cNode fill:#FFFFFF,stroke:#06B6D4,stroke-width:2.4px,color:#0F172A,font-weight:bold;
  classDef iNode fill:#FFFFFF,stroke:#3B82F6,stroke-width:2.5px,color:#0F172A,font-weight:bold;
  classDef bNode fill:#FFFFFF,stroke:#22C55E,stroke-width:2.4px,color:#0F172A,font-weight:bold;
  classDef sNode fill:#FFFFFF,stroke:#8B5CF6,stroke-width:2.2px,color:#1F2937;
  classDef vNode fill:#FFFBEB,stroke:#F59E0B,stroke-width:2px,color:#78350F,font-weight:bold;

  class C,E cNode;
  class A,Q iNode;
  class O,X bNode;
  class D,G,N sNode;
  class V1,V2,V3 vNode;

  style L1 fill:#ECFEFF,stroke:#99F6E4,stroke-width:1.5px,rx:10,ry:10;
  style L2 fill:#EFF6FF,stroke:#BFDBFE,stroke-width:1.5px,rx:10,ry:10;
  style L3 fill:#F0FDF4,stroke:#BBF7D0,stroke-width:1.5px,rx:10,ry:10;
  style L4 fill:#F5F3FF,stroke:#DDD6FE,stroke-width:1.5px,rx:10,ry:10;
  style L5 fill:#FFFBEB,stroke:#FDE68A,stroke-width:1.5px,rx:10,ry:10;

  linkStyle 0,1,2 stroke:#2563EB,stroke-width:2.4px;
  linkStyle 3,4 stroke:#16A34A,stroke-width:2.2px;
  linkStyle 5 stroke:#F59E0B,stroke-width:2px,stroke-dasharray: 5 4;
  linkStyle 6,7 stroke:#8B5CF6,stroke-width:2px;
  linkStyle 8,9 stroke:#0EA5E9,stroke-width:2px;
  linkStyle 10,11,12 stroke:#EF4444,stroke-width:1.9px;
```

## 1) End-to-End System Context

```mermaid
graph LR
  subgraph Customer_Channel["Customer & Ops Channel"]
    WA[WhatsApp Campaign Link]
    U[Customer Mobile/Web App]
    D[Ops Agent Dashboard]
  end

  subgraph Platform_Core["Platform Core"]
    FE[React WebRTC Frontend]
    GW[Kong API Gateway]
    ORCH[LangGraph + Temporal Orchestration]
    SES[Session Service]
    STT[STT Service]
    CV[Computer Vision Service]
    RISK[Risk + LLM Service]
    OFFER[Offer Engine Service]
    AUDIT[Audit Service]
    NTF[Notification Service]
  end

  subgraph Data_and_Stream["Data & Stream Layer"]
    PG[(PostgreSQL + pgvector)]
    KAFKA[(Kafka Event Bus)]
    REDIS[(Redis Cache / Queue)]
    ES[(Elasticsearch)]
    S3[(S3 WORM Storage)]
  end

  subgraph External_Integrations["External Integrations"]
    DAILY[Daily.co / WebRTC Infra]
    BUREAU[CIBIL / Bureau APIs]
    AOAI[Azure OpenAI]
  end

  subgraph Cross_Cutting["Cross-Cutting Controls"]
    VAULT[Vault Secrets]
    ISTIO[Istio mTLS + AuthZ]
    OBS[Prometheus / Loki / Jaeger / Grafana]
  end

  WA --> U
  U --> FE
  D --> FE
  FE --> GW
  GW --> ORCH

  ORCH --> SES
  ORCH --> STT
  ORCH --> CV
  ORCH --> RISK
  ORCH --> OFFER
  ORCH --> AUDIT
  ORCH --> NTF

  FE --> DAILY
  STT --> AOAI
  RISK --> AOAI
  RISK --> BUREAU

  SES --> KAFKA
  STT --> KAFKA
  CV --> KAFKA
  RISK --> KAFKA
  OFFER --> KAFKA
  AUDIT --> KAFKA

  SES --> PG
  RISK --> PG
  OFFER --> PG
  AUDIT --> PG

  STT --> REDIS
  CV --> REDIS
  AUDIT --> ES
  AUDIT --> S3

  VAULT -.-> SES
  VAULT -.-> STT
  VAULT -.-> CV
  VAULT -.-> RISK
  VAULT -.-> OFFER
  VAULT -.-> AUDIT

  ISTIO -.-> GW
  ISTIO -.-> ORCH
  ISTIO -.-> SES
  ISTIO -.-> STT
  ISTIO -.-> CV
  ISTIO -.-> RISK
  ISTIO -.-> OFFER
  ISTIO -.-> AUDIT

  OBS -.-> GW
  OBS -.-> ORCH
  OBS -.-> SES
  OBS -.-> STT
  OBS -.-> CV
  OBS -.-> RISK
  OBS -.-> OFFER
  OBS -.-> AUDIT
```

## 2) Layered Architecture View

```mermaid
graph TD
  L1[Presentation Layer\nReact + WebRTC + Dashboard]
  L2[Gateway Layer\nKong + Auth + Rate Limit]
  L3[Orchestration Layer\nLangGraph + Temporal]
  L4[Domain Services Layer\nSession/STT/CV/Risk/Offer/Audit]
  L5[AI/ML Layer\nWhisper/DeepFace/GPT/XGBoost]
  L6[Data Layer\nPostgreSQL/Kafka/Redis/ES/S3]
  L7[Platform Layer\nKubernetes/Istio/Helm/ArgoCD]
  L8[Observability & Security\nOTel + Prometheus/Loki/Jaeger + Vault]

  L1 --> L2 --> L3 --> L4 --> L5 --> L6
  L7 -. supports .-> L2
  L7 -. supports .-> L3
  L7 -. supports .-> L4
  L8 -. governs .-> L2
  L8 -. governs .-> L3
  L8 -. governs .-> L4
  L8 -. governs .-> L5
  L8 -. governs .-> L6
```

## 3) Onboarding Orchestration State Machine

```mermaid
stateDiagram-v2
  [*] --> SessionInit
  SessionInit --> VideoCapture

  VideoCapture --> STT_Capture
  VideoCapture --> CV_Analysis

  STT_Capture --> ConsentValidator
  CV_Analysis --> AgeValidator

  ConsentValidator --> DataFusion
  AgeValidator --> DataFusion

  DataFusion --> BureauEnrichment
  BureauEnrichment --> RiskScoring

  RiskScoring --> OfferGeneration: eligible
  RiskScoring --> RejectionHandler: ineligible / fraud

  OfferGeneration --> AuditCommit
  RejectionHandler --> AuditCommit
  AuditCommit --> [*]
```

## 4) Runtime Interaction Sequence (Happy Path)

```mermaid
sequenceDiagram
  autonumber
  participant C as Customer
  participant FE as Frontend (React/WebRTC)
  participant GW as API Gateway
  participant OR as Orchestrator
  participant ST as STT Service
  participant CV as CV Service
  participant RS as Risk+LLM Service
  participant OF as Offer Service
  participant AU as Audit Service
  participant KB as Kafka

  C->>FE: Open campaign link and join call
  FE->>GW: Create session
  GW->>OR: Route session_init
  OR->>AU: Emit SessionCreated audit event
  AU->>KB: Publish audit event

  FE->>GW: Stream audio chunks + frame references
  GW->>OR: video_capture payloads
  OR->>ST: Process audio
  OR->>CV: Process frames

  ST-->>OR: Transcript + consent signals
  CV-->>OR: Age/liveness result

  OR->>RS: Fused profile + bureau lookup request
  RS-->>OR: Risk band + persona

  OR->>OF: Generate offer
  OF-->>OR: Offer payload + EMI options

  OR->>AU: Commit final decision and artifacts
  AU->>KB: Publish OfferGenerated / SessionCompleted
  OR-->>FE: Return offer to customer UI
  FE-->>C: Display personalized offer
```

## 5) Event Streaming and Consumers

```mermaid
graph LR
  SES[Session Service] --> T1[session.events]
  STT[STT Service] --> T2[stt.transcripts]
  CV[CV Service] --> T3[cv.results]
  RISK[Risk Service] --> T4[risk.scores]
  OFFER[Offer Service] --> T5[offers.generated]
  FRAUD[Fraud Signals] --> T6[fraud.alerts]
  AUDIT[Audit Service] --> T7[audit.events]

  T1 --> C1[Audit Consumer]
  T1 --> C2[Analytics Consumer]

  T2 --> C3[NLU Consumer]
  T2 --> C4[Consent Consumer]

  T3 --> C5[Fraud Detection Consumer]
  T3 --> C6[Data Fusion Consumer]

  T4 --> C7[Offer Consumer]
  T4 --> C8[Audit Consumer]

  T5 --> C9[Notification Consumer]
  T5 --> C10[Analytics Consumer]

  T6 --> C11[Fraud Ops Consumer]
  T6 --> C12[Compliance Consumer]

  T7 --> C13[Immutable Audit Store]
```

## 6) Zero-Trust Security and Trust Boundaries

```mermaid
graph TD
  subgraph Internet_Boundary["Untrusted Boundary"]
    Client[Customer Device]
  end

  subgraph Edge_Boundary["Edge Boundary"]
    WAF[Cloudflare WAF]
    GW[Kong Gateway]
  end

  subgraph Service_Mesh_Boundary["Trusted Mesh Boundary (mTLS)"]
    ORCH[Orchestrator]
    SVC[Domain Services]
    AI[AI/ML Services]
  end

  subgraph Data_Boundary["Data Security Boundary"]
    DB[(PostgreSQL)]
    EV[(Kafka)]
    OBJ[(S3 WORM)]
    IDX[(Elasticsearch)]
  end

  subgraph Secret_Boundary["Secret & Identity Boundary"]
    VAULT[Vault]
    CM[cert-manager / SPIFFE]
  end

  Client --> WAF --> GW
  GW --> ORCH
  ORCH --> SVC
  ORCH --> AI
  SVC --> DB
  SVC --> EV
  SVC --> IDX
  SVC --> OBJ

  VAULT -. dynamic secrets .-> SVC
  VAULT -. dynamic secrets .-> AI
  CM -. mTLS identities .-> ORCH
  CM -. mTLS identities .-> SVC
  CM -. mTLS identities .-> AI
```

## 7) Deployment Topology (EKS Multi-AZ)

```mermaid
graph TB
  subgraph Region["AWS Region: ap-south-1 (Primary)"]
    subgraph EKS["EKS Cluster"]
      SYS[System Node Group\nm6i.xlarge]
      API[API/Services Node Group\nm6i.2xlarge]
      GPU_STT[GPU STT Node Group\ng5.2xlarge]
      GPU_CV[GPU CV Node Group\ng5.xlarge]
      MLS[ML Serving Node Group\nm6i.4xlarge]
      MON[Monitoring Node Group\nm6i.xlarge]
    end

    RDS[(PostgreSQL RDS Multi-AZ)]
    MSK[(Kafka Cluster)]
    S3[(S3 WORM)]
    REDIS[(Redis Cluster)]
  end

  subgraph DR["DR Region: ap-south-2 (Warm Standby)"]
    EKS_DR[EKS Standby]
    RDS_DR[(RDS Cross-Region Replica)]
    KAFKA_DR[(Kafka Mirror)]
    S3_DR[(S3 Replication Target)]
  end

  API --> RDS
  API --> MSK
  API --> REDIS
  API --> S3

  RDS --> RDS_DR
  MSK --> KAFKA_DR
  S3 --> S3_DR
```

## 8) CI/CD and Release Flow

```mermaid
graph TD
  A[Code Push / PR] --> B[Lint + Type Check + Unit Tests]
  B --> C[SAST + Dependency + Container Scan]
  C --> D[Build Artifacts]
  D --> E[Preview Env Deploy]
  E --> F[Integration + E2E + Performance Tests]
  F --> G[Merge to Main]
  G --> H[Staging Deploy via ArgoCD]
  H --> I[Smoke + QA Signoff]
  I --> J[Production Blue/Green Deploy]
  J --> K[Post-Deploy SLO Guardrails]
  K --> L[Auto Rollback if Error Budget Breach]
```

## 9) Bounded Context Service Dependency View

```mermaid
graph LR
  SESSION[session]
  STT[stt]
  CV[cv]
  RISK[risk]
  OFFER[offer]
  AUDIT[audit]
  CONTRACTS[contracts.events]

  SESSION --> CONTRACTS
  STT --> CONTRACTS
  CV --> CONTRACTS
  RISK --> CONTRACTS
  OFFER --> CONTRACTS
  AUDIT --> CONTRACTS

  SESSION --> AUDIT
  STT --> RISK
  CV --> RISK
  RISK --> OFFER
  OFFER --> AUDIT
```
