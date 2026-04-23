# pi-mono Model Selection & Prompting Research

**Generated:** 2026-04-19 04:18 UTC  
**Repository:** `badlogic/pi-mono`  
**Output target:** `C:\Users\pvish\OneDrive - UCB-O365\Desktop\tenzor\pi-mono-model-selection-prompting-research.md`

## Executive Summary

pi-mono uses a layered model-selection strategy: model catalog bootstrap (`MODELS`) + custom merges (`models.json` and extension providers) + runtime priority resolution (CLI > scoped > saved default > first authenticated/default provider). This makes it strong for mixed environments (hosted + local + proxy models), but requires disciplined compatibility flags and prompt governance.

**Decision framework (high level):**

- **Need max coding/reasoning quality:** prefer top-tier reasoning-capable models and set higher thinking/effort levels where supported.
- **Need speed/cost efficiency:** prefer flash/haiku-like fast tiers, lower effort levels, tight prompt constraints.
- **Need private/self-hosted routing:** use `models.json` or `registerProvider()` with explicit `baseUrl`, `api`, `apiKey`/OAuth, and `compat`.
- **Need stable prompt behavior:** keep a hardened base system prompt, append minimal deltas (`appendSystemPrompt`), and use prompt templates for task-level specialization.

All required appendix files were fetched and verified.

---

## 1) Decision Framework for Selecting Models by Use Case

| Use case | Primary goal | Recommended model strategy in pi-mono | Key implementation levers |
|---|---|---|---|
| Complex coding / long-horizon agentic work | Max capability | Choose strongest reasoning model available; allow higher effort/thinking where supported | `findInitialModel()` priority + `supportsXhigh()` + provider defaults ([C1], [C2], [C3]) |
| Fast iterative coding / low-latency loops | Speed + acceptable quality | Use fast model families and lower effort/thinking when possible | Provider defaults + `compat` + model-specific overrides ([C1], [C4], [D1]) |
| Enterprise proxy / governance routing | Control + compliance | Keep built-in provider IDs, override `baseUrl`/headers; optionally route per model via `modelOverrides` | `loadBuiltInModels()` override merge + docs guidance ([C5], [D2]) |
| Local/self-hosted models (Ollama/vLLM/LM Studio) | Custom infra + cost control | Define providers/models in `~/.pi/agent/models.json`; set OpenAI-compat flags explicitly | schema/validation + parse defaults + compat fields ([C6], [D3]) |
| Dynamic extension-defined providers | Runtime customization | Use `registerProvider()` / `unregisterProvider()`; choose replace-vs-override behavior intentionally | runtime registration path + refresh semantics ([C7], [D4]) |

### Practical selection algorithm (recommended)

1. Define workload class: **quality-critical**, **latency-critical**, or **compliance-critical**.
2. Select provider(s) and candidate models; verify auth and endpoint compatibility.
3. Encode routing/customization in `models.json` or extension registration.
4. Dry-run with CLI resolution paths (`--provider`, `--model`, scope patterns) and inspect fallback behavior.
5. Tune thinking/effort and prompt constraints jointly; re-evaluate with representative tasks.

---

## 2) Detailed Code-Backed Findings (pi-mono)

### 2.1 Model catalog, resolution, and fallback are explicitly layered

- Core model catalog initializes from generated `MODELS` into an in-memory registry (`getProviders`, `getModels`, `getModel`). ([C2])
- Coding-agent defaults are provider-specific (`defaultModelPerProvider`) and used as fallbacks. ([C1])
- CLI model resolution supports provider/model parsing, exact/fuzzy matching, strict invalid-thinking handling, and fallback custom model IDs. ([C8])
- Initial model selection priority is explicit: CLI > scoped model > saved default > first available/default provider match. ([C3])
- Session restore validates both model existence and auth; otherwise falls back deterministically. ([C9])

**Implication:** pi-mono is robust for heterogeneous fleets but can silently shift models if fallback paths are not monitored.

### 2.2 Custom-purpose model customization is first-class

- `ModelRegistry` validates and parses `models.json` with TypeBox+Ajv schema, including provider-level and model-level `compat`. ([C6])
- Built-in providers can be overridden at provider or per-model level (`modelOverrides`) without replacing full catalog. ([C5])
- Custom models merge by `(provider,id)` with custom entries replacing collisions. ([C10])
- Auth/header resolution supports auth storage + config values; optional `authHeader` injects `Authorization: Bearer`. ([C11])
- Extension runtime supports `registerProvider()` replacement or override-only semantics and safe rollback via `unregisterProvider()`+`refresh()`. ([C7])

**Implication:** For custom purpose use, prefer override-first for stability; use full replacement only when model set divergence is intentional.

### 2.3 System prompt architecture supports replace, append, and contextual composition

- `buildSystemPrompt` supports `customPrompt`, `appendSystemPrompt`, tool-filtered visibility, additional guidelines, project context files, and skills injection. ([C12])
- With `customPrompt`, base default is replaced, then append/context/skills/date/cwd are still composed in a controlled order. ([C12])
- Prompt templates add reusable task-level prompts from global/project/explicit paths with argument substitution (`$1`, `$@`, `${@:N}`). ([C13])
- Agent runtime forwards the resolved `systemPrompt` directly at LLM call boundary (`llmContext.systemPrompt`). ([C14])
- Stream routing is model API-driven (`model.api` -> provider implementation), so prompt behavior and provider compatibility are tightly coupled. ([C15])

**Implication:** Keep a minimal, auditable base system prompt and externalize task variation to templates to avoid brittle monolithic prompts.

### 2.4 Thinking/effort compatibility is model- and provider-sensitive

- `supportsXhigh()` currently recognizes GPT-5.x and Opus 4.6/4.7 families by model-id heuristics. ([C2])
- `compat` contains controls for developer/system role, reasoning effort mapping, strict mode, and routing hints. ([C6], [C5])

**Implication:** Always align prompt strategy with compat flags; mismatched role/effort expectations are a common source of degraded behavior.

---

## 3) Official Web-Doc Citations for Model Strategy and Prompting Guidance

### Model strategy guidance

- **Anthropic Models Overview** recommends starting with the highest-capability model for hardest tasks, and provides explicit speed/cost/capability tradeoffs across Opus/Sonnet/Haiku families. (<https://docs.anthropic.com/en/docs/about-claude/models/overview>) [W1]
- **Google Gemini Models** distinguishes price-performance fast tiers (Flash) vs advanced reasoning tiers (Pro), and clarifies stable/preview/latest naming behavior for production risk management. (<https://ai.google.dev/gemini-api/docs/models>) [W2]

### Prompting guidance

- **Anthropic Prompt Engineering Overview** emphasizes defining success criteria + evals before prompt iteration and notes that some issues (latency/cost) are solved by model choice, not prompt tweaks. (<https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview>) [W3]
- **Anthropic Prompting Best Practices** provides effort-level tuning guidance (`xhigh`/`high`) for coding/agentic use and cautions on verbosity/literalism shifts. (<https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/claude-prompting-best-practices>) [W4]
- **Google Prompting Strategies** recommends clear instructions, constraints, explicit format control, and few-shot examples for reliability. (<https://ai.google.dev/gemini-api/docs/prompting-strategies>) [W5]

> Note: OpenAI Help/Docs pages were not retrievable from this environment (HTTP 403), so they were excluded from evidence.

---

## 4) Explicit Answers

## How to choose model for my custom purpose?

Use this checklist:

1. **Classify your workload** (quality-critical, latency-critical, compliance-critical).
2. **Pick base provider/model family** using public tradeoff docs ([W1], [W2]).
3. **Implement in pi-mono**:
   - `models.json` for static org policy/custom infra.
   - `registerProvider()` for runtime/dynamic extension logic.
4. **Set compatibility flags early** (`supportsDeveloperRole`, `supportsReasoningEffort`, routing hints) to avoid protocol mismatch.
5. **Validate resolution paths** (CLI, scoped patterns, restore, fallbacks) under realistic failure modes.
6. **Evaluate with representative tasks**, then tune effort/thinking and prompt style together.

## How to customize system prompt safely?

Use a defense-in-depth pattern:

1. Keep a **small, stable base prompt** for non-negotiables.
2. Add minimal context via `appendSystemPrompt` instead of replacing base unless necessary.
3. Use **prompt templates** for task-specific expansions rather than mutating global system instructions.
4. Keep model/provider `compat` aligned with prompt assumptions (developer vs system role, reasoning controls).
5. Ensure prompt changes are tested with the same model/effort tier used in production.
6. Audit for accidental tool-policy drift whenever prompt guidelines/tool lists change.

---

## 5) Code Citation Index (path + line references)

- **[C1]** `packages/coding-agent/src/core/model-resolver.ts:13-38, 467-553`
- **[C2]** `packages/ai/src/models.ts:1-82`
- **[C3]** `packages/coding-agent/src/core/model-resolver.ts:467-553`
- **[C4]** `packages/coding-agent/src/core/model-resolver.ts:246-303`
- **[C5]** `packages/coding-agent/src/core/model-registry.ts:365-410, 430-455`
- **[C6]** `packages/coding-agent/src/core/model-registry.ts:37-181, 465-560`
- **[C7]** `packages/coding-agent/src/core/model-registry.ts:704-817`
- **[C8]** `packages/coding-agent/src/core/model-resolver.ts:328-458, 180-233`
- **[C9]** `packages/coding-agent/src/core/model-resolver.ts:557-627`
- **[C10]** `packages/coding-agent/src/core/model-registry.ts:398-410`
- **[C11]** `packages/coding-agent/src/core/model-registry.ts:635-687`
- **[C12]** `packages/coding-agent/src/core/system-prompt.ts:8-172`
- **[C13]** `packages/coding-agent/src/core/prompt-templates.ts:24-102, 177-296`
- **[C14]** `packages/agent/src/agent-loop.ts:251-271`
- **[C15]** `packages/ai/src/stream.ts:17-59`
- **[D1]** `packages/coding-agent/docs/models.md:120-203, 272-312`
- **[D2]** `packages/coding-agent/docs/models.md:204-270`
- **[D3]** `packages/coding-agent/docs/models.md:16-119, 143-165`
- **[D4]** `packages/coding-agent/docs/custom-provider.md:3-149, 151-199`

### Web citation index

- **[W1]** Anthropic models overview: <https://docs.anthropic.com/en/docs/about-claude/models/overview>
- **[W2]** Google Gemini models: <https://ai.google.dev/gemini-api/docs/models>
- **[W3]** Anthropic prompt engineering overview: <https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview>
- **[W4]** Anthropic Claude prompting best practices: <https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/claude-prompting-best-practices>
- **[W5]** Google prompting strategies: <https://ai.google.dev/gemini-api/docs/prompting-strategies>

---

## 6) Verbatim Full-Code Appendix

### `packages/coding-agent/src/core/model-resolver.ts`

```ts
/**
 * Model resolution, scoping, and initial selection
 */

import type { ThinkingLevel } from "@mariozechner/pi-agent-core";
import { type Api, type KnownProvider, type Model, modelsAreEqual } from "@mariozechner/pi-ai";
import chalk from "chalk";
import { minimatch } from "minimatch";
import { isValidThinkingLevel } from "../cli/args.js";
import { DEFAULT_THINKING_LEVEL } from "./defaults.js";
import type { ModelRegistry } from "./model-registry.js";

/** Default model IDs for each known provider */
export const defaultModelPerProvider: Record<KnownProvider, string> = {
 "amazon-bedrock": "us.anthropic.claude-opus-4-6-v1",
 anthropic: "claude-opus-4-6",
 openai: "gpt-5.4",
 "azure-openai-responses": "gpt-5.2",
 "openai-codex": "gpt-5.4",
 google: "gemini-2.5-pro",
 "google-gemini-cli": "gemini-2.5-pro",
 "google-antigravity": "gemini-3.1-pro-high",
 "google-vertex": "gemini-3-pro-preview",
 "github-copilot": "gpt-4o",
 openrouter: "openai/gpt-5.1-codex",
 "vercel-ai-gateway": "anthropic/claude-opus-4-6",
 xai: "grok-4-fast-non-reasoning",
 groq: "openai/gpt-oss-120b",
 cerebras: "zai-glm-4.7",
 zai: "glm-5",
 mistral: "devstral-medium-latest",
 minimax: "MiniMax-M2.7",
 "minimax-cn": "MiniMax-M2.7",
 huggingface: "moonshotai/Kimi-K2.5",
 opencode: "claude-opus-4-6",
 "opencode-go": "kimi-k2.5",
 "kimi-coding": "kimi-for-coding",
};

export interface ScopedModel {
 model: Model<Api>;
 /** Thinking level if explicitly specified in pattern (e.g., "model:high"), undefined otherwise */
 thinkingLevel?: ThinkingLevel;
}

/**
 * Helper to check if a model ID looks like an alias (no date suffix)
 * Dates are typically in format: -20241022 or -20250929
 */
function isAlias(id: string): boolean {
 // Check if ID ends with -latest
 if (id.endsWith("-latest")) return true;

 // Check if ID ends with a date pattern (-YYYYMMDD)
 const datePattern = /-\d{8}$/;
 return !datePattern.test(id);
}

/**
 * Find an exact model reference match.
 * Supports either a bare model id or a canonical provider/modelId reference.
 * When matching by bare id, ambiguous matches across providers are rejected.
 */
export function findExactModelReferenceMatch(
 modelReference: string,
 availableModels: Model<Api>[],
): Model<Api> | undefined {
 const trimmedReference = modelReference.trim();
 if (!trimmedReference) {
  return undefined;
 }

 const normalizedReference = trimmedReference.toLowerCase();

 const canonicalMatches = availableModels.filter(
  (model) => `${model.provider}/${model.id}`.toLowerCase() === normalizedReference,
 );
 if (canonicalMatches.length === 1) {
  return canonicalMatches[0];
 }
 if (canonicalMatches.length > 1) {
  return undefined;
 }

 const slashIndex = trimmedReference.indexOf("/");
 if (slashIndex !== -1) {
  const provider = trimmedReference.substring(0, slashIndex).trim();
  const modelId = trimmedReference.substring(slashIndex + 1).trim();
  if (provider && modelId) {
   const providerMatches = availableModels.filter(
    (model) =>
     model.provider.toLowerCase() === provider.toLowerCase() &&
     model.id.toLowerCase() === modelId.toLowerCase(),
   );
   if (providerMatches.length === 1) {
    return providerMatches[0];
   }
   if (providerMatches.length > 1) {
    return undefined;
   }
  }
 }

 const idMatches = availableModels.filter((model) => model.id.toLowerCase() === normalizedReference);
 return idMatches.length === 1 ? idMatches[0] : undefined;
}

/**
 * Try to match a pattern to a model from the available models list.
 * Returns the matched model or undefined if no match found.
 */
function tryMatchModel(modelPattern: string, availableModels: Model<Api>[]): Model<Api> | undefined {
 const exactMatch = findExactModelReferenceMatch(modelPattern, availableModels);
 if (exactMatch) {
  return exactMatch;
 }

 // No exact match - fall back to partial matching
 const matches = availableModels.filter(
  (m) =>
   m.id.toLowerCase().includes(modelPattern.toLowerCase()) ||
   m.name?.toLowerCase().includes(modelPattern.toLowerCase()),
 );

 if (matches.length === 0) {
  return undefined;
 }

 // Separate into aliases and dated versions
 const aliases = matches.filter((m) => isAlias(m.id));
 const datedVersions = matches.filter((m) => !isAlias(m.id));

 if (aliases.length > 0) {
  // Prefer alias - if multiple aliases, pick the one that sorts highest
  aliases.sort((a, b) => b.id.localeCompare(a.id));
  return aliases[0];
 } else {
  // No alias found, pick latest dated version
  datedVersions.sort((a, b) => b.id.localeCompare(a.id));
  return datedVersions[0];
 }
}

export interface ParsedModelResult {
 model: Model<Api> | undefined;
 /** Thinking level if explicitly specified in pattern, undefined otherwise */
 thinkingLevel?: ThinkingLevel;
 warning: string | undefined;
}

function buildFallbackModel(provider: string, modelId: string, availableModels: Model<Api>[]): Model<Api> | undefined {
 const providerModels = availableModels.filter((m) => m.provider === provider);
 if (providerModels.length === 0) return undefined;

 const defaultId = defaultModelPerProvider[provider as KnownProvider];
 const baseModel = defaultId
  ? (providerModels.find((m) => m.id === defaultId) ?? providerModels[0])
  : providerModels[0];

 return {
  ...baseModel,
  id: modelId,
  name: modelId,
 };
}

/**
 * Parse a pattern to extract model and thinking level.
 * Handles models with colons in their IDs (e.g., OpenRouter's :exacto suffix).
 *
 * Algorithm:
 * 1. Try to match full pattern as a model
 * 2. If found, return it with "off" thinking level
 * 3. If not found and has colons, split on last colon:
 *    - If suffix is valid thinking level, use it and recurse on prefix
 *    - If suffix is invalid, warn and recurse on prefix with "off"
 *
 * @internal Exported for testing
 */
export function parseModelPattern(
 pattern: string,
 availableModels: Model<Api>[],
 options?: { allowInvalidThinkingLevelFallback?: boolean },
): ParsedModelResult {
 // Try exact match first
 const exactMatch = tryMatchModel(pattern, availableModels);
 if (exactMatch) {
  return { model: exactMatch, thinkingLevel: undefined, warning: undefined };
 }

 // No match - try splitting on last colon if present
 const lastColonIndex = pattern.lastIndexOf(":");
 if (lastColonIndex === -1) {
  // No colons, pattern simply doesn't match any model
  return { model: undefined, thinkingLevel: undefined, warning: undefined };
 }

 const prefix = pattern.substring(0, lastColonIndex);
 const suffix = pattern.substring(lastColonIndex + 1);

 if (isValidThinkingLevel(suffix)) {
  // Valid thinking level - recurse on prefix and use this level
  const result = parseModelPattern(prefix, availableModels, options);
  if (result.model) {
   // Only use this thinking level if no warning from inner recursion
   return {
    model: result.model,
    thinkingLevel: result.warning ? undefined : suffix,
    warning: result.warning,
   };
  }
  return result;
 } else {
  // Invalid suffix
  const allowFallback = options?.allowInvalidThinkingLevelFallback ?? true;
  if (!allowFallback) {
   // In strict mode (CLI --model parsing), treat it as part of the model id and fail.
   // This avoids accidentally resolving to a different model.
   return { model: undefined, thinkingLevel: undefined, warning: undefined };
  }

  // Scope mode: recurse on prefix and warn
  const result = parseModelPattern(prefix, availableModels, options);
  if (result.model) {
   return {
    model: result.model,
    thinkingLevel: undefined,
    warning: `Invalid thinking level "${suffix}" in pattern "${pattern}". Using default instead.`,
   };
  }
  return result;
 }
}

/**
 * Resolve model patterns to actual Model objects with optional thinking levels
 * Format: "pattern:level" where :level is optional
 * For each pattern, finds all matching models and picks the best version:
 * 1. Prefer alias (e.g., claude-sonnet-4-5) over dated versions (claude-sonnet-4-5-20250929)
 * 2. If no alias, pick the latest dated version
 *
 * Supports models with colons in their IDs (e.g., OpenRouter's model:exacto).
 * The algorithm tries to match the full pattern first, then progressively
 * strips colon-suffixes to find a match.
 */
export async function resolveModelScope(patterns: string[], modelRegistry: ModelRegistry): Promise<ScopedModel[]> {
 const availableModels = await modelRegistry.getAvailable();
 const scopedModels: ScopedModel[] = [];

 for (const pattern of patterns) {
  // Check if pattern contains glob characters
  if (pattern.includes("*") || pattern.includes("?") || pattern.includes("[")) {
   // Extract optional thinking level suffix (e.g., "provider/*:high")
   const colonIdx = pattern.lastIndexOf(":");
   let globPattern = pattern;
   let thinkingLevel: ThinkingLevel | undefined;

   if (colonIdx !== -1) {
    const suffix = pattern.substring(colonIdx + 1);
    if (isValidThinkingLevel(suffix)) {
     thinkingLevel = suffix;
     globPattern = pattern.substring(0, colonIdx);
    }
   }

   // Match against "provider/modelId" format OR just model ID
   // This allows "*sonnet*" to match without requiring "anthropic/*sonnet*"
   const matchingModels = availableModels.filter((m) => {
    const fullId = `${m.provider}/${m.id}`;
    return minimatch(fullId, globPattern, { nocase: true }) || minimatch(m.id, globPattern, { nocase: true });
   });

   if (matchingModels.length === 0) {
    console.warn(chalk.yellow(`Warning: No models match pattern "${pattern}"`));
    continue;
   }

   for (const model of matchingModels) {
    if (!scopedModels.find((sm) => modelsAreEqual(sm.model, model))) {
     scopedModels.push({ model, thinkingLevel });
    }
   }
   continue;
  }

  const { model, thinkingLevel, warning } = parseModelPattern(pattern, availableModels);

  if (warning) {
   console.warn(chalk.yellow(`Warning: ${warning}`));
  }

  if (!model) {
   console.warn(chalk.yellow(`Warning: No models match pattern "${pattern}"`));
   continue;
  }

  // Avoid duplicates
  if (!scopedModels.find((sm) => modelsAreEqual(sm.model, model))) {
   scopedModels.push({ model, thinkingLevel });
  }
 }

 return scopedModels;
}

export interface ResolveCliModelResult {
 model: Model<Api> | undefined;
 thinkingLevel?: ThinkingLevel;
 warning: string | undefined;
 /**
  * Error message suitable for CLI display.
  * When set, model will be undefined.
  */
 error: string | undefined;
}

/**
 * Resolve a single model from CLI flags.
 *
 * Supports:
 * - --provider <provider> --model <pattern>
 * - --model <provider>/<pattern>
 * - Fuzzy matching (same rules as model scoping: exact id, then partial id/name)
 *
 * Note: This does not apply the thinking level by itself, but it may *parse* and
 * return a thinking level from "<pattern>:<thinking>" so the caller can apply it.
 */
export function resolveCliModel(options: {
 cliProvider?: string;
 cliModel?: string;
 modelRegistry: ModelRegistry;
}): ResolveCliModelResult {
 const { cliProvider, cliModel, modelRegistry } = options;

 if (!cliModel) {
  return { model: undefined, warning: undefined, error: undefined };
 }

 // Important: use *all* models here, not just models with pre-configured auth.
 // This allows "--api-key" to be used for first-time setup.
 const availableModels = modelRegistry.getAll();
 if (availableModels.length === 0) {
  return {
   model: undefined,
   warning: undefined,
   error: "No models available. Check your installation or add models to models.json.",
  };
 }

 // Build canonical provider lookup (case-insensitive)
 const providerMap = new Map<string, string>();
 for (const m of availableModels) {
  providerMap.set(m.provider.toLowerCase(), m.provider);
 }

 let provider = cliProvider ? providerMap.get(cliProvider.toLowerCase()) : undefined;
 if (cliProvider && !provider) {
  return {
   model: undefined,
   warning: undefined,
   error: `Unknown provider "${cliProvider}". Use --list-models to see available providers/models.`,
  };
 }

 // If no explicit --provider, try to interpret "provider/model" format first.
 // When the prefix before the first slash matches a known provider, prefer that
 // interpretation over matching models whose IDs literally contain slashes
 // (e.g. "zai/glm-5" should resolve to provider=zai, model=glm-5, not to a
 // vercel-ai-gateway model with id "zai/glm-5").
 let pattern = cliModel;
 let inferredProvider = false;

 if (!provider) {
  const slashIndex = cliModel.indexOf("/");
  if (slashIndex !== -1) {
   const maybeProvider = cliModel.substring(0, slashIndex);
   const canonical = providerMap.get(maybeProvider.toLowerCase());
   if (canonical) {
    provider = canonical;
    pattern = cliModel.substring(slashIndex + 1);
    inferredProvider = true;
   }
  }
 }

 // If no provider was inferred from the slash, try exact matches without provider inference.
 // This handles models whose IDs naturally contain slashes (e.g. OpenRouter-style IDs).
 if (!provider) {
  const lower = cliModel.toLowerCase();
  const exact = availableModels.find(
   (m) => m.id.toLowerCase() === lower || `${m.provider}/${m.id}`.toLowerCase() === lower,
  );
  if (exact) {
   return { model: exact, warning: undefined, thinkingLevel: undefined, error: undefined };
  }
 }

 if (cliProvider && provider) {
  // If both were provided, tolerate --model <provider>/<pattern> by stripping the provider prefix
  const prefix = `${provider}/`;
  if (cliModel.toLowerCase().startsWith(prefix.toLowerCase())) {
   pattern = cliModel.substring(prefix.length);
  }
 }

 const candidates = provider ? availableModels.filter((m) => m.provider === provider) : availableModels;
 const { model, thinkingLevel, warning } = parseModelPattern(pattern, candidates, {
  allowInvalidThinkingLevelFallback: false,
 });

 if (model) {
  return { model, thinkingLevel, warning, error: undefined };
 }

 // If we inferred a provider from the slash but found no match within that provider,
 // fall back to matching the full input as a raw model id across all models.
 // This handles OpenRouter-style IDs like "openai/gpt-4o:extended" where "openai"
 // looks like a provider but the full string is actually a model id on openrouter.
 if (inferredProvider) {
  const lower = cliModel.toLowerCase();
  const exact = availableModels.find(
   (m) => m.id.toLowerCase() === lower || `${m.provider}/${m.id}`.toLowerCase() === lower,
  );
  if (exact) {
   return { model: exact, warning: undefined, thinkingLevel: undefined, error: undefined };
  }
  // Also try parseModelPattern on the full input against all models
  const fallback = parseModelPattern(cliModel, availableModels, {
   allowInvalidThinkingLevelFallback: false,
  });
  if (fallback.model) {
   return {
    model: fallback.model,
    thinkingLevel: fallback.thinkingLevel,
    warning: fallback.warning,
    error: undefined,
   };
  }
 }

 if (provider) {
  const fallbackModel = buildFallbackModel(provider, pattern, availableModels);
  if (fallbackModel) {
   const fallbackWarning = warning
    ? `${warning} Model "${pattern}" not found for provider "${provider}". Using custom model id.`
    : `Model "${pattern}" not found for provider "${provider}". Using custom model id.`;
   return { model: fallbackModel, thinkingLevel: undefined, warning: fallbackWarning, error: undefined };
  }
 }

 const display = provider ? `${provider}/${pattern}` : cliModel;
 return {
  model: undefined,
  thinkingLevel: undefined,
  warning,
  error: `Model "${display}" not found. Use --list-models to see available models.`,
 };
}

export interface InitialModelResult {
 model: Model<Api> | undefined;
 thinkingLevel: ThinkingLevel;
 fallbackMessage: string | undefined;
}

/**
 * Find the initial model to use based on priority:
 * 1. CLI args (provider + model)
 * 2. First model from scoped models (if not continuing/resuming)
 * 3. Restored from session (if continuing/resuming)
 * 4. Saved default from settings
 * 5. First available model with valid API key
 */
export async function findInitialModel(options: {
 cliProvider?: string;
 cliModel?: string;
 scopedModels: ScopedModel[];
 isContinuing: boolean;
 defaultProvider?: string;
 defaultModelId?: string;
 defaultThinkingLevel?: ThinkingLevel;
 modelRegistry: ModelRegistry;
}): Promise<InitialModelResult> {
 const {
  cliProvider,
  cliModel,
  scopedModels,
  isContinuing,
  defaultProvider,
  defaultModelId,
  defaultThinkingLevel,
  modelRegistry,
 } = options;

 let model: Model<Api> | undefined;
 let thinkingLevel: ThinkingLevel = DEFAULT_THINKING_LEVEL;

 // 1. CLI args take priority
 if (cliProvider && cliModel) {
  const resolved = resolveCliModel({
   cliProvider,
   cliModel,
   modelRegistry,
  });
  if (resolved.error) {
   console.error(chalk.red(resolved.error));
   process.exit(1);
  }
  if (resolved.model) {
   return { model: resolved.model, thinkingLevel: DEFAULT_THINKING_LEVEL, fallbackMessage: undefined };
  }
 }

 // 2. Use first model from scoped models (skip if continuing/resuming)
 if (scopedModels.length > 0 && !isContinuing) {
  return {
   model: scopedModels[0].model,
   thinkingLevel: scopedModels[0].thinkingLevel ?? defaultThinkingLevel ?? DEFAULT_THINKING_LEVEL,
   fallbackMessage: undefined,
  };
 }

 // 3. Try saved default from settings
 if (defaultProvider && defaultModelId) {
  const found = modelRegistry.find(defaultProvider, defaultModelId);
  if (found) {
   model = found;
   if (defaultThinkingLevel) {
    thinkingLevel = defaultThinkingLevel;
   }
   return { model, thinkingLevel, fallbackMessage: undefined };
  }
 }

 // 4. Try first available model with valid API key
 const availableModels = await modelRegistry.getAvailable();

 if (availableModels.length > 0) {
  // Try to find a default model from known providers
  for (const provider of Object.keys(defaultModelPerProvider) as KnownProvider[]) {
   const defaultId = defaultModelPerProvider[provider];
   const match = availableModels.find((m) => m.provider === provider && m.id === defaultId);
   if (match) {
    return { model: match, thinkingLevel: DEFAULT_THINKING_LEVEL, fallbackMessage: undefined };
   }
  }

  // If no default found, use first available
  return { model: availableModels[0], thinkingLevel: DEFAULT_THINKING_LEVEL, fallbackMessage: undefined };
 }

 // 5. No model found
 return { model: undefined, thinkingLevel: DEFAULT_THINKING_LEVEL, fallbackMessage: undefined };
}

/**
 * Restore model from session, with fallback to available models
 */
export async function restoreModelFromSession(
 savedProvider: string,
 savedModelId: string,
 currentModel: Model<Api> | undefined,
 shouldPrintMessages: boolean,
 modelRegistry: ModelRegistry,
): Promise<{ model: Model<Api> | undefined; fallbackMessage: string | undefined }> {
 const restoredModel = modelRegistry.find(savedProvider, savedModelId);

 // Check if restored model exists and still has auth configured
 const hasConfiguredAuth = restoredModel ? modelRegistry.hasConfiguredAuth(restoredModel) : false;

 if (restoredModel && hasConfiguredAuth) {
  if (shouldPrintMessages) {
   console.log(chalk.dim(`Restored model: ${savedProvider}/${savedModelId}`));
  }
  return { model: restoredModel, fallbackMessage: undefined };
 }

 // Model not found or no API key - fall back
 const reason = !restoredModel ? "model no longer exists" : "no auth configured";

 if (shouldPrintMessages) {
  console.error(chalk.yellow(`Warning: Could not restore model ${savedProvider}/${savedModelId} (${reason}).`));
 }

 // If we already have a model, use it as fallback
 if (currentModel) {
  if (shouldPrintMessages) {
   console.log(chalk.dim(`Falling back to: ${currentModel.provider}/${currentModel.id}`));
  }
  return {
   model: currentModel,
   fallbackMessage: `Could not restore model ${savedProvider}/${savedModelId} (${reason}). Using ${currentModel.provider}/${currentModel.id}.`,
  };
 }

 // Try to find any available model
 const availableModels = await modelRegistry.getAvailable();

 if (availableModels.length > 0) {
  // Try to find a default model from known providers
  let fallbackModel: Model<Api> | undefined;
  for (const provider of Object.keys(defaultModelPerProvider) as KnownProvider[]) {
   const defaultId = defaultModelPerProvider[provider];
   const match = availableModels.find((m) => m.provider === provider && m.id === defaultId);
   if (match) {
    fallbackModel = match;
    break;
   }
  }

  // If no default found, use first available
  if (!fallbackModel) {
   fallbackModel = availableModels[0];
  }

  if (shouldPrintMessages) {
   console.log(chalk.dim(`Falling back to: ${fallbackModel.provider}/${fallbackModel.id}`));
  }

  return {
   model: fallbackModel,
   fallbackMessage: `Could not restore model ${savedProvider}/${savedModelId} (${reason}). Using ${fallbackModel.provider}/${fallbackModel.id}.`,
  };
 }

 // No models available
 return { model: undefined, fallbackMessage: undefined };
}

```

### `packages/coding-agent/src/core/model-registry.ts`

```ts
/**
 * Model registry - manages built-in and custom models, provides API key resolution.
 */

import {
 type Api,
 type AssistantMessageEventStream,
 type Context,
 getModels,
 getProviders,
 type KnownProvider,
 type Model,
 type OAuthProviderInterface,
 type OpenAICompletionsCompat,
 type OpenAIResponsesCompat,
 registerApiProvider,
 resetApiProviders,
 type SimpleStreamOptions,
} from "@mariozechner/pi-ai";
import { registerOAuthProvider, resetOAuthProviders } from "@mariozechner/pi-ai/oauth";
import { type Static, Type } from "@sinclair/typebox";
import AjvModule from "ajv";
import { existsSync, readFileSync } from "fs";
import { join } from "path";
import { getAgentDir } from "../config.js";
import type { AuthStorage } from "./auth-storage.js";
import {
 clearConfigValueCache,
 resolveConfigValueOrThrow,
 resolveConfigValueUncached,
 resolveHeadersOrThrow,
} from "./resolve-config-value.js";

const Ajv = (AjvModule as any).default || AjvModule;
const ajv = new Ajv();

// Schema for OpenRouter routing preferences
const PercentileCutoffsSchema = Type.Object({
 p50: Type.Optional(Type.Number()),
 p75: Type.Optional(Type.Number()),
 p90: Type.Optional(Type.Number()),
 p99: Type.Optional(Type.Number()),
});

const OpenRouterRoutingSchema = Type.Object({
 allow_fallbacks: Type.Optional(Type.Boolean()),
 require_parameters: Type.Optional(Type.Boolean()),
 data_collection: Type.Optional(Type.Union([Type.Literal("deny"), Type.Literal("allow")])),
 zdr: Type.Optional(Type.Boolean()),
 enforce_distillable_text: Type.Optional(Type.Boolean()),
 order: Type.Optional(Type.Array(Type.String())),
 only: Type.Optional(Type.Array(Type.String())),
 ignore: Type.Optional(Type.Array(Type.String())),
 quantizations: Type.Optional(Type.Array(Type.String())),
 sort: Type.Optional(
  Type.Union([
   Type.String(),
   Type.Object({
    by: Type.Optional(Type.String()),
    partition: Type.Optional(Type.Union([Type.String(), Type.Null()])),
   }),
  ]),
 ),
 max_price: Type.Optional(
  Type.Object({
   prompt: Type.Optional(Type.Union([Type.Number(), Type.String()])),
   completion: Type.Optional(Type.Union([Type.Number(), Type.String()])),
   image: Type.Optional(Type.Union([Type.Number(), Type.String()])),
   audio: Type.Optional(Type.Union([Type.Number(), Type.String()])),
   request: Type.Optional(Type.Union([Type.Number(), Type.String()])),
  }),
 ),
 preferred_min_throughput: Type.Optional(Type.Union([Type.Number(), PercentileCutoffsSchema])),
 preferred_max_latency: Type.Optional(Type.Union([Type.Number(), PercentileCutoffsSchema])),
});

// Schema for Vercel AI Gateway routing preferences
const VercelGatewayRoutingSchema = Type.Object({
 only: Type.Optional(Type.Array(Type.String())),
 order: Type.Optional(Type.Array(Type.String())),
});

// Schema for OpenAI compatibility settings
const ReasoningEffortMapSchema = Type.Object({
 minimal: Type.Optional(Type.String()),
 low: Type.Optional(Type.String()),
 medium: Type.Optional(Type.String()),
 high: Type.Optional(Type.String()),
 xhigh: Type.Optional(Type.String()),
});

const OpenAICompletionsCompatSchema = Type.Object({
 supportsStore: Type.Optional(Type.Boolean()),
 supportsDeveloperRole: Type.Optional(Type.Boolean()),
 supportsReasoningEffort: Type.Optional(Type.Boolean()),
 reasoningEffortMap: Type.Optional(ReasoningEffortMapSchema),
 supportsUsageInStreaming: Type.Optional(Type.Boolean()),
 maxTokensField: Type.Optional(Type.Union([Type.Literal("max_completion_tokens"), Type.Literal("max_tokens")])),
 requiresToolResultName: Type.Optional(Type.Boolean()),
 requiresAssistantAfterToolResult: Type.Optional(Type.Boolean()),
 requiresThinkingAsText: Type.Optional(Type.Boolean()),
 thinkingFormat: Type.Optional(
  Type.Union([
   Type.Literal("openai"),
   Type.Literal("openrouter"),
   Type.Literal("zai"),
   Type.Literal("qwen"),
   Type.Literal("qwen-chat-template"),
  ]),
 ),
 openRouterRouting: Type.Optional(OpenRouterRoutingSchema),
 vercelGatewayRouting: Type.Optional(VercelGatewayRoutingSchema),
 supportsStrictMode: Type.Optional(Type.Boolean()),
});

const OpenAIResponsesCompatSchema = Type.Object({
 // Reserved for future use
});

const OpenAICompatSchema = Type.Union([OpenAICompletionsCompatSchema, OpenAIResponsesCompatSchema]);

// Schema for custom model definition
// Most fields are optional with sensible defaults for local models (Ollama, LM Studio, etc.)
const ModelDefinitionSchema = Type.Object({
 id: Type.String({ minLength: 1 }),
 name: Type.Optional(Type.String({ minLength: 1 })),
 api: Type.Optional(Type.String({ minLength: 1 })),
 baseUrl: Type.Optional(Type.String({ minLength: 1 })),
 reasoning: Type.Optional(Type.Boolean()),
 input: Type.Optional(Type.Array(Type.Union([Type.Literal("text"), Type.Literal("image")]))),
 cost: Type.Optional(
  Type.Object({
   input: Type.Number(),
   output: Type.Number(),
   cacheRead: Type.Number(),
   cacheWrite: Type.Number(),
  }),
 ),
 contextWindow: Type.Optional(Type.Number()),
 maxTokens: Type.Optional(Type.Number()),
 headers: Type.Optional(Type.Record(Type.String(), Type.String())),
 compat: Type.Optional(OpenAICompatSchema),
});

// Schema for per-model overrides (all fields optional, merged with built-in model)
const ModelOverrideSchema = Type.Object({
 name: Type.Optional(Type.String({ minLength: 1 })),
 reasoning: Type.Optional(Type.Boolean()),
 input: Type.Optional(Type.Array(Type.Union([Type.Literal("text"), Type.Literal("image")]))),
 cost: Type.Optional(
  Type.Object({
   input: Type.Optional(Type.Number()),
   output: Type.Optional(Type.Number()),
   cacheRead: Type.Optional(Type.Number()),
   cacheWrite: Type.Optional(Type.Number()),
  }),
 ),
 contextWindow: Type.Optional(Type.Number()),
 maxTokens: Type.Optional(Type.Number()),
 headers: Type.Optional(Type.Record(Type.String(), Type.String())),
 compat: Type.Optional(OpenAICompatSchema),
});

type ModelOverride = Static<typeof ModelOverrideSchema>;

const ProviderConfigSchema = Type.Object({
 baseUrl: Type.Optional(Type.String({ minLength: 1 })),
 apiKey: Type.Optional(Type.String({ minLength: 1 })),
 api: Type.Optional(Type.String({ minLength: 1 })),
 headers: Type.Optional(Type.Record(Type.String(), Type.String())),
 compat: Type.Optional(OpenAICompatSchema),
 authHeader: Type.Optional(Type.Boolean()),
 models: Type.Optional(Type.Array(ModelDefinitionSchema)),
 modelOverrides: Type.Optional(Type.Record(Type.String(), ModelOverrideSchema)),
});

const ModelsConfigSchema = Type.Object({
 providers: Type.Record(Type.String(), ProviderConfigSchema),
});

ajv.addSchema(ModelsConfigSchema, "ModelsConfig");

type ModelsConfig = Static<typeof ModelsConfigSchema>;

/** Provider override config (baseUrl, compat) without request auth/headers */
interface ProviderOverride {
 baseUrl?: string;
 compat?: Model<Api>["compat"];
}

interface ProviderRequestConfig {
 apiKey?: string;
 headers?: Record<string, string>;
 authHeader?: boolean;
}

export type ResolvedRequestAuth =
 | {
   ok: true;
   apiKey?: string;
   headers?: Record<string, string>;
   }
 | {
   ok: false;
   error: string;
   };

/** Result of loading custom models from models.json */
interface CustomModelsResult {
 models: Model<Api>[];
 /** Providers with baseUrl/headers/apiKey overrides for built-in models */
 overrides: Map<string, ProviderOverride>;
 /** Per-model overrides: provider -> modelId -> override */
 modelOverrides: Map<string, Map<string, ModelOverride>>;
 error: string | undefined;
}

function emptyCustomModelsResult(error?: string): CustomModelsResult {
 return { models: [], overrides: new Map(), modelOverrides: new Map(), error };
}

function mergeCompat(
 baseCompat: Model<Api>["compat"],
 overrideCompat: ModelOverride["compat"],
): Model<Api>["compat"] | undefined {
 if (!overrideCompat) return baseCompat;

 const base = baseCompat as OpenAICompletionsCompat | OpenAIResponsesCompat | undefined;
 const override = overrideCompat as OpenAICompletionsCompat | OpenAIResponsesCompat;
 const merged = { ...base, ...override } as OpenAICompletionsCompat | OpenAIResponsesCompat;

 const baseCompletions = base as OpenAICompletionsCompat | undefined;
 const overrideCompletions = override as OpenAICompletionsCompat;
 const mergedCompletions = merged as OpenAICompletionsCompat;

 if (baseCompletions?.openRouterRouting || overrideCompletions.openRouterRouting) {
  mergedCompletions.openRouterRouting = {
   ...baseCompletions?.openRouterRouting,
   ...overrideCompletions.openRouterRouting,
  };
 }

 if (baseCompletions?.vercelGatewayRouting || overrideCompletions.vercelGatewayRouting) {
  mergedCompletions.vercelGatewayRouting = {
   ...baseCompletions?.vercelGatewayRouting,
   ...overrideCompletions.vercelGatewayRouting,
  };
 }

 return merged as Model<Api>["compat"];
}

/**
 * Deep merge a model override into a model.
 * Handles nested objects (cost, compat) by merging rather than replacing.
 */
function applyModelOverride(model: Model<Api>, override: ModelOverride): Model<Api> {
 const result = { ...model };

 // Simple field overrides
 if (override.name !== undefined) result.name = override.name;
 if (override.reasoning !== undefined) result.reasoning = override.reasoning;
 if (override.input !== undefined) result.input = override.input as ("text" | "image")[];
 if (override.contextWindow !== undefined) result.contextWindow = override.contextWindow;
 if (override.maxTokens !== undefined) result.maxTokens = override.maxTokens;

 // Merge cost (partial override)
 if (override.cost) {
  result.cost = {
   input: override.cost.input ?? model.cost.input,
   output: override.cost.output ?? model.cost.output,
   cacheRead: override.cost.cacheRead ?? model.cost.cacheRead,
   cacheWrite: override.cost.cacheWrite ?? model.cost.cacheWrite,
  };
 }

 // Deep merge compat
 result.compat = mergeCompat(model.compat, override.compat);

 return result;
}

/** Clear the config value command cache. Exported for testing. */
export const clearApiKeyCache = clearConfigValueCache;

/**
 * Model registry - loads and manages models, resolves API keys via AuthStorage.
 */
export class ModelRegistry {
 private models: Model<Api>[] = [];
 private providerRequestConfigs: Map<string, ProviderRequestConfig> = new Map();
 private modelRequestHeaders: Map<string, Record<string, string>> = new Map();
 private registeredProviders: Map<string, ProviderConfigInput> = new Map();
 private loadError: string | undefined = undefined;

 private constructor(
  readonly authStorage: AuthStorage,
  private modelsJsonPath: string | undefined,
 ) {
  this.loadModels();
 }

 static create(authStorage: AuthStorage, modelsJsonPath: string = join(getAgentDir(), "models.json")): ModelRegistry {
  return new ModelRegistry(authStorage, modelsJsonPath);
 }

 static inMemory(authStorage: AuthStorage): ModelRegistry {
  return new ModelRegistry(authStorage, undefined);
 }

 /**
  * Reload models from disk (built-in + custom from models.json).
  */
 refresh(): void {
  this.providerRequestConfigs.clear();
  this.modelRequestHeaders.clear();
  this.loadError = undefined;

  // Ensure dynamic API/OAuth registrations are rebuilt from current provider state.
  resetApiProviders();
  resetOAuthProviders();

  this.loadModels();

  for (const [providerName, config] of this.registeredProviders.entries()) {
   this.applyProviderConfig(providerName, config);
  }
 }

 /**
  * Get any error from loading models.json (undefined if no error).
  */
 getError(): string | undefined {
  return this.loadError;
 }

 private loadModels(): void {
  // Load custom models and overrides from models.json
  const {
   models: customModels,
   overrides,
   modelOverrides,
   error,
  } = this.modelsJsonPath ? this.loadCustomModels(this.modelsJsonPath) : emptyCustomModelsResult();

  if (error) {
   this.loadError = error;
   // Keep built-in models even if custom models failed to load
  }

  const builtInModels = this.loadBuiltInModels(overrides, modelOverrides);
  let combined = this.mergeCustomModels(builtInModels, customModels);

  // Let OAuth providers modify their models (e.g., update baseUrl)
  for (const oauthProvider of this.authStorage.getOAuthProviders()) {
   const cred = this.authStorage.get(oauthProvider.id);
   if (cred?.type === "oauth" && oauthProvider.modifyModels) {
    combined = oauthProvider.modifyModels(combined, cred);
   }
  }

  this.models = combined;
 }

 /** Load built-in models and apply provider/model overrides */
 private loadBuiltInModels(
  overrides: Map<string, ProviderOverride>,
  modelOverrides: Map<string, Map<string, ModelOverride>>,
 ): Model<Api>[] {
  return getProviders().flatMap((provider) => {
   const models = getModels(provider as KnownProvider) as Model<Api>[];
   const providerOverride = overrides.get(provider);
   const perModelOverrides = modelOverrides.get(provider);

   return models.map((m) => {
    let model = m;

    // Apply provider-level baseUrl/headers/compat override
    if (providerOverride) {
     model = {
      ...model,
      baseUrl: providerOverride.baseUrl ?? model.baseUrl,
      compat: mergeCompat(model.compat, providerOverride.compat),
     };
    }

    // Apply per-model override
    const modelOverride = perModelOverrides?.get(m.id);
    if (modelOverride) {
     model = applyModelOverride(model, modelOverride);
    }

    return model;
   });
  });
 }

 /** Merge custom models into built-in list by provider+id (custom wins on conflicts). */
 private mergeCustomModels(builtInModels: Model<Api>[], customModels: Model<Api>[]): Model<Api>[] {
  const merged = [...builtInModels];
  for (const customModel of customModels) {
   const existingIndex = merged.findIndex((m) => m.provider === customModel.provider && m.id === customModel.id);
   if (existingIndex >= 0) {
    merged[existingIndex] = customModel;
   } else {
    merged.push(customModel);
   }
  }
  return merged;
 }

 private loadCustomModels(modelsJsonPath: string): CustomModelsResult {
  if (!existsSync(modelsJsonPath)) {
   return emptyCustomModelsResult();
  }

  try {
   const content = readFileSync(modelsJsonPath, "utf-8");
   const config: ModelsConfig = JSON.parse(content);

   // Validate schema
   const validate = ajv.getSchema("ModelsConfig")!;
   if (!validate(config)) {
    const errors =
     validate.errors?.map((e: any) => `  - ${e.instancePath || "root"}: ${e.message}`).join("\n") ||
     "Unknown schema error";
    return emptyCustomModelsResult(`Invalid models.json schema:\n${errors}\n\nFile: ${modelsJsonPath}`);
   }

   // Additional validation
   this.validateConfig(config);

   const overrides = new Map<string, ProviderOverride>();
   const modelOverrides = new Map<string, Map<string, ModelOverride>>();

   for (const [providerName, providerConfig] of Object.entries(config.providers)) {
    if (providerConfig.baseUrl || providerConfig.compat) {
     overrides.set(providerName, {
      baseUrl: providerConfig.baseUrl,
      compat: providerConfig.compat,
     });
    }

    this.storeProviderRequestConfig(providerName, providerConfig);

    if (providerConfig.modelOverrides) {
     modelOverrides.set(providerName, new Map(Object.entries(providerConfig.modelOverrides)));
     for (const [modelId, modelOverride] of Object.entries(providerConfig.modelOverrides)) {
      this.storeModelHeaders(providerName, modelId, modelOverride.headers);
     }
    }
   }

   return { models: this.parseModels(config), overrides, modelOverrides, error: undefined };
  } catch (error) {
   if (error instanceof SyntaxError) {
    return emptyCustomModelsResult(`Failed to parse models.json: ${error.message}\n\nFile: ${modelsJsonPath}`);
   }
   return emptyCustomModelsResult(
    `Failed to load models.json: ${error instanceof Error ? error.message : error}\n\nFile: ${modelsJsonPath}`,
   );
  }
 }

 private validateConfig(config: ModelsConfig): void {
  const builtInProviders = new Set<string>(getProviders());

  for (const [providerName, providerConfig] of Object.entries(config.providers)) {
   const isBuiltIn = builtInProviders.has(providerName);
   const hasProviderApi = !!providerConfig.api;
   const models = providerConfig.models ?? [];
   const hasModelOverrides =
    providerConfig.modelOverrides && Object.keys(providerConfig.modelOverrides).length > 0;

   if (models.length === 0) {
    // Override-only config: needs baseUrl, compat, modelOverrides, or some combination.
    if (!providerConfig.baseUrl && !providerConfig.compat && !hasModelOverrides) {
     throw new Error(
      `Provider ${providerName}: must specify "baseUrl", "compat", "modelOverrides", or "models".`,
     );
    }
   } else if (!isBuiltIn) {
    // Non-built-in providers with custom models require endpoint + auth.
    if (!providerConfig.baseUrl) {
     throw new Error(`Provider ${providerName}: "baseUrl" is required when defining custom models.`);
    }
    if (!providerConfig.apiKey) {
     throw new Error(`Provider ${providerName}: "apiKey" is required when defining custom models.`);
    }
   }
   // Built-in providers with custom models: baseUrl/apiKey/api are optional,
   // inherited from built-in models. Auth comes from env vars / auth storage.

   for (const modelDef of models) {
    const hasModelApi = !!modelDef.api;

    if (!hasProviderApi && !hasModelApi && !isBuiltIn) {
     throw new Error(
      `Provider ${providerName}, model ${modelDef.id}: no "api" specified. Set at provider or model level.`,
     );
    }
    // For built-in providers, api is optional — inherited from built-in models.

    if (!modelDef.id) throw new Error(`Provider ${providerName}: model missing "id"`);
    // Validate contextWindow/maxTokens only if provided (they have defaults)
    if (modelDef.contextWindow !== undefined && modelDef.contextWindow <= 0)
     throw new Error(`Provider ${providerName}, model ${modelDef.id}: invalid contextWindow`);
    if (modelDef.maxTokens !== undefined && modelDef.maxTokens <= 0)
     throw new Error(`Provider ${providerName}, model ${modelDef.id}: invalid maxTokens`);
   }
  }
 }

 private parseModels(config: ModelsConfig): Model<Api>[] {
  const models: Model<Api>[] = [];
  const builtInProviders = new Set<string>(getProviders());

  // Cache built-in defaults (api, baseUrl) per provider, extracted from first model.
  const builtInDefaultsCache = new Map<string, { api: string; baseUrl: string }>();
  const getBuiltInDefaults = (providerName: string): { api: string; baseUrl: string } | undefined => {
   if (!builtInProviders.has(providerName)) return undefined;
   if (builtInDefaultsCache.has(providerName)) return builtInDefaultsCache.get(providerName);
   const builtIn = getModels(providerName as KnownProvider) as Model<Api>[];
   if (builtIn.length === 0) return undefined;
   const defaults = { api: builtIn[0].api, baseUrl: builtIn[0].baseUrl };
   builtInDefaultsCache.set(providerName, defaults);
   return defaults;
  };

  for (const [providerName, providerConfig] of Object.entries(config.providers)) {
   const modelDefs = providerConfig.models ?? [];
   if (modelDefs.length === 0) continue; // Override-only, no custom models

   const builtInDefaults = getBuiltInDefaults(providerName);

   for (const modelDef of modelDefs) {
    const api = modelDef.api ?? providerConfig.api ?? builtInDefaults?.api;
    if (!api) continue;

    const baseUrl = modelDef.baseUrl ?? providerConfig.baseUrl ?? builtInDefaults?.baseUrl;
    if (!baseUrl) continue;

    const compat = mergeCompat(providerConfig.compat, modelDef.compat);
    this.storeModelHeaders(providerName, modelDef.id, modelDef.headers);

    const defaultCost = { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 };
    models.push({
     id: modelDef.id,
     name: modelDef.name ?? modelDef.id,
     api: api as Api,
     provider: providerName,
     baseUrl,
     reasoning: modelDef.reasoning ?? false,
     input: (modelDef.input ?? ["text"]) as ("text" | "image")[],
     cost: modelDef.cost ?? defaultCost,
     contextWindow: modelDef.contextWindow ?? 128000,
     maxTokens: modelDef.maxTokens ?? 16384,
     headers: undefined,
     compat,
    } as Model<Api>);
   }
  }

  return models;
 }

 /**
  * Get all models (built-in + custom).
  * If models.json had errors, returns only built-in models.
  */
 getAll(): Model<Api>[] {
  return this.models;
 }

 /**
  * Get only models that have auth configured.
  * This is a fast check that doesn't refresh OAuth tokens.
  */
 getAvailable(): Model<Api>[] {
  return this.models.filter((m) => this.hasConfiguredAuth(m));
 }

 /**
  * Find a model by provider and ID.
  */
 find(provider: string, modelId: string): Model<Api> | undefined {
  return this.models.find((m) => m.provider === provider && m.id === modelId);
 }

 /**
  * Get API key for a model.
  */
 hasConfiguredAuth(model: Model<Api>): boolean {
  return (
   this.authStorage.hasAuth(model.provider) ||
   this.providerRequestConfigs.get(model.provider)?.apiKey !== undefined
  );
 }

 private getModelRequestKey(provider: string, modelId: string): string {
  return `${provider}:${modelId}`;
 }

 private storeProviderRequestConfig(
  providerName: string,
  config: {
   apiKey?: string;
   headers?: Record<string, string>;
   authHeader?: boolean;
  },
 ): void {
  if (!config.apiKey && !config.headers && !config.authHeader) {
   return;
  }

  this.providerRequestConfigs.set(providerName, {
   apiKey: config.apiKey,
   headers: config.headers,
   authHeader: config.authHeader,
  });
 }

 private storeModelHeaders(providerName: string, modelId: string, headers?: Record<string, string>): void {
  const key = this.getModelRequestKey(providerName, modelId);
  if (!headers || Object.keys(headers).length === 0) {
   this.modelRequestHeaders.delete(key);
   return;
  }
  this.modelRequestHeaders.set(key, headers);
 }

 /**
  * Get API key and request headers for a model.
  */
 async getApiKeyAndHeaders(model: Model<Api>): Promise<ResolvedRequestAuth> {
  try {
   const providerConfig = this.providerRequestConfigs.get(model.provider);
   const apiKeyFromAuthStorage = await this.authStorage.getApiKey(model.provider, { includeFallback: false });
   const apiKey =
    apiKeyFromAuthStorage ??
    (providerConfig?.apiKey
     ? resolveConfigValueOrThrow(providerConfig.apiKey, `API key for provider "${model.provider}"`)
     : undefined);

   const providerHeaders = resolveHeadersOrThrow(providerConfig?.headers, `provider "${model.provider}"`);
   const modelHeaders = resolveHeadersOrThrow(
    this.modelRequestHeaders.get(this.getModelRequestKey(model.provider, model.id)),
    `model "${model.provider}/${model.id}"`,
   );

   let headers =
    model.headers || providerHeaders || modelHeaders
     ? { ...model.headers, ...providerHeaders, ...modelHeaders }
     : undefined;

   if (providerConfig?.authHeader) {
    if (!apiKey) {
     return { ok: false, error: `No API key found for "${model.provider}"` };
    }
    headers = { ...headers, Authorization: `Bearer ${apiKey}` };
   }

   return {
    ok: true,
    apiKey,
    headers: headers && Object.keys(headers).length > 0 ? headers : undefined,
   };
  } catch (error) {
   return {
    ok: false,
    error: error instanceof Error ? error.message : String(error),
   };
  }
 }

 /**
  * Get API key for a provider.
  */
 async getApiKeyForProvider(provider: string): Promise<string | undefined> {
  const apiKey = await this.authStorage.getApiKey(provider, { includeFallback: false });
  if (apiKey !== undefined) {
   return apiKey;
  }

  const providerApiKey = this.providerRequestConfigs.get(provider)?.apiKey;
  return providerApiKey ? resolveConfigValueUncached(providerApiKey) : undefined;
 }

 /**
  * Check if a model is using OAuth credentials (subscription).
  */
 isUsingOAuth(model: Model<Api>): boolean {
  const cred = this.authStorage.get(model.provider);
  return cred?.type === "oauth";
 }

 /**
  * Register a provider dynamically (from extensions).
  *
  * If provider has models: replaces all existing models for this provider.
  * If provider has only baseUrl/headers: overrides existing models' URLs.
  * If provider has oauth: registers OAuth provider for /login support.
  */
 registerProvider(providerName: string, config: ProviderConfigInput): void {
  this.validateProviderConfig(providerName, config);
  this.applyProviderConfig(providerName, config);
  this.registeredProviders.set(providerName, config);
 }

 /**
  * Unregister a previously registered provider.
  *
  * Removes the provider from the registry and reloads models from disk so that
  * built-in models overridden by this provider are restored to their original state.
  * Also resets dynamic OAuth and API stream registrations before reapplying
  * remaining dynamic providers.
  * Has no effect if the provider was never registered.
  */
 unregisterProvider(providerName: string): void {
  if (!this.registeredProviders.has(providerName)) return;
  this.registeredProviders.delete(providerName);
  this.refresh();
 }

 private validateProviderConfig(providerName: string, config: ProviderConfigInput): void {
  if (config.streamSimple && !config.api) {
   throw new Error(`Provider ${providerName}: "api" is required when registering streamSimple.`);
  }

  if (!config.models || config.models.length === 0) {
   return;
  }

  if (!config.baseUrl) {
   throw new Error(`Provider ${providerName}: "baseUrl" is required when defining models.`);
  }
  if (!config.apiKey && !config.oauth) {
   throw new Error(`Provider ${providerName}: "apiKey" or "oauth" is required when defining models.`);
  }

  for (const modelDef of config.models) {
   const api = modelDef.api || config.api;
   if (!api) {
    throw new Error(`Provider ${providerName}, model ${modelDef.id}: no "api" specified.`);
   }
  }
 }

 private applyProviderConfig(providerName: string, config: ProviderConfigInput): void {
  // Register OAuth provider if provided
  if (config.oauth) {
   // Ensure the OAuth provider ID matches the provider name
   const oauthProvider: OAuthProviderInterface = {
    ...config.oauth,
    id: providerName,
   };
   registerOAuthProvider(oauthProvider);
  }

  if (config.streamSimple) {
   const streamSimple = config.streamSimple;
   registerApiProvider(
    {
     api: config.api!,
     stream: (model, context, options) => streamSimple(model, context, options as SimpleStreamOptions),
     streamSimple,
    },
    `provider:${providerName}`,
   );
  }

  this.storeProviderRequestConfig(providerName, config);

  if (config.models && config.models.length > 0) {
   // Full replacement: remove existing models for this provider
   this.models = this.models.filter((m) => m.provider !== providerName);

   // Parse and add new models
   for (const modelDef of config.models) {
    const api = modelDef.api || config.api;
    this.storeModelHeaders(providerName, modelDef.id, modelDef.headers);

    this.models.push({
     id: modelDef.id,
     name: modelDef.name,
     api: api as Api,
     provider: providerName,
     baseUrl: config.baseUrl!,
     reasoning: modelDef.reasoning,
     input: modelDef.input as ("text" | "image")[],
     cost: modelDef.cost,
     contextWindow: modelDef.contextWindow,
     maxTokens: modelDef.maxTokens,
     headers: undefined,
     compat: modelDef.compat,
    } as Model<Api>);
   }

   // Apply OAuth modifyModels if credentials exist (e.g., to update baseUrl)
   if (config.oauth?.modifyModels) {
    const cred = this.authStorage.get(providerName);
    if (cred?.type === "oauth") {
     this.models = config.oauth.modifyModels(this.models, cred);
    }
   }
  } else if (config.baseUrl || config.headers) {
   // Override-only: update baseUrl for existing models. Request headers are resolved per request.
   this.models = this.models.map((m) => {
    if (m.provider !== providerName) return m;
    return {
     ...m,
     baseUrl: config.baseUrl ?? m.baseUrl,
    };
   });
  }
 }
}

/**
 * Input type for registerProvider API.
 */
export interface ProviderConfigInput {
 baseUrl?: string;
 apiKey?: string;
 api?: Api;
 streamSimple?: (model: Model<Api>, context: Context, options?: SimpleStreamOptions) => AssistantMessageEventStream;
 headers?: Record<string, string>;
 authHeader?: boolean;
 /** OAuth provider for /login support */
 oauth?: Omit<OAuthProviderInterface, "id">;
 models?: Array<{
  id: string;
  name: string;
  api?: Api;
  baseUrl?: string;
  reasoning: boolean;
  input: ("text" | "image")[];
  cost: { input: number; output: number; cacheRead: number; cacheWrite: number };
  contextWindow: number;
  maxTokens: number;
  headers?: Record<string, string>;
  compat?: Model<Api>["compat"];
 }>;
}

```

### `packages/coding-agent/src/core/system-prompt.ts`

```ts
/**
 * System prompt construction and project context loading
 */

import { getDocsPath, getExamplesPath, getReadmePath } from "../config.js";
import { formatSkillsForPrompt, type Skill } from "./skills.js";

export interface BuildSystemPromptOptions {
 /** Custom system prompt (replaces default). */
 customPrompt?: string;
 /** Tools to include in prompt. Default: [read, bash, edit, write] */
 selectedTools?: string[];
 /** Optional one-line tool snippets keyed by tool name. */
 toolSnippets?: Record<string, string>;
 /** Additional guideline bullets appended to the default system prompt guidelines. */
 promptGuidelines?: string[];
 /** Text to append to system prompt. */
 appendSystemPrompt?: string;
 /** Working directory. Default: process.cwd() */
 cwd?: string;
 /** Pre-loaded context files. */
 contextFiles?: Array<{ path: string; content: string }>;
 /** Pre-loaded skills. */
 skills?: Skill[];
}

/** Build the system prompt with tools, guidelines, and context */
export function buildSystemPrompt(options: BuildSystemPromptOptions = {}): string {
 const {
  customPrompt,
  selectedTools,
  toolSnippets,
  promptGuidelines,
  appendSystemPrompt,
  cwd,
  contextFiles: providedContextFiles,
  skills: providedSkills,
 } = options;
 const resolvedCwd = cwd ?? process.cwd();
 const promptCwd = resolvedCwd.replace(/\\/g, "/");

 const now = new Date();
 const year = now.getFullYear();
 const month = String(now.getMonth() + 1).padStart(2, "0");
 const day = String(now.getDate()).padStart(2, "0");
 const date = `${year}-${month}-${day}`;

 const appendSection = appendSystemPrompt ? `\n\n${appendSystemPrompt}` : "";

 const contextFiles = providedContextFiles ?? [];
 const skills = providedSkills ?? [];

 if (customPrompt) {
  let prompt = customPrompt;

  if (appendSection) {
   prompt += appendSection;
  }

  // Append project context files
  if (contextFiles.length > 0) {
   prompt += "\n\n# Project Context\n\n";
   prompt += "Project-specific instructions and guidelines:\n\n";
   for (const { path: filePath, content } of contextFiles) {
    prompt += `## ${filePath}\n\n${content}\n\n`;
   }
  }

  // Append skills section (only if read tool is available)
  const customPromptHasRead = !selectedTools || selectedTools.includes("read");
  if (customPromptHasRead && skills.length > 0) {
   prompt += formatSkillsForPrompt(skills);
  }

  // Add date and working directory last
  prompt += `\nCurrent date: ${date}`;
  prompt += `\nCurrent working directory: ${promptCwd}`;

  return prompt;
 }

 // Get absolute paths to documentation and examples
 const readmePath = getReadmePath();
 const docsPath = getDocsPath();
 const examplesPath = getExamplesPath();

 // Build tools list based on selected tools.
 // A tool appears in Available tools only when the caller provides a one-line snippet.
 const tools = selectedTools || ["read", "bash", "edit", "write"];
 const visibleTools = tools.filter((name) => !!toolSnippets?.[name]);
 const toolsList =
  visibleTools.length > 0 ? visibleTools.map((name) => `- ${name}: ${toolSnippets![name]}`).join("\n") : "(none)";

 // Build guidelines based on which tools are actually available
 const guidelinesList: string[] = [];
 const guidelinesSet = new Set<string>();
 const addGuideline = (guideline: string): void => {
  if (guidelinesSet.has(guideline)) {
   return;
  }
  guidelinesSet.add(guideline);
  guidelinesList.push(guideline);
 };

 const hasBash = tools.includes("bash");
 const hasGrep = tools.includes("grep");
 const hasFind = tools.includes("find");
 const hasLs = tools.includes("ls");
 const hasRead = tools.includes("read");

 // File exploration guidelines
 if (hasBash && !hasGrep && !hasFind && !hasLs) {
  addGuideline("Use bash for file operations like ls, rg, find");
 } else if (hasBash && (hasGrep || hasFind || hasLs)) {
  addGuideline("Prefer grep/find/ls tools over bash for file exploration (faster, respects .gitignore)");
 }

 for (const guideline of promptGuidelines ?? []) {
  const normalized = guideline.trim();
  if (normalized.length > 0) {
   addGuideline(normalized);
  }
 }

 // Always include these
 addGuideline("Be concise in your responses");
 addGuideline("Show file paths clearly when working with files");

 const guidelines = guidelinesList.map((g) => `- ${g}`).join("\n");

 let prompt = `You are an expert coding assistant operating inside pi, a coding agent harness. You help users by reading files, executing commands, editing code, and writing new files.

Available tools:
${toolsList}

In addition to the tools above, you may have access to other custom tools depending on the project.

Guidelines:
${guidelines}

Pi documentation (read only when the user asks about pi itself, its SDK, extensions, themes, skills, or TUI):
- Main documentation: ${readmePath}
- Additional docs: ${docsPath}
- Examples: ${examplesPath} (extensions, custom tools, SDK)
- When asked about: extensions (docs/extensions.md, examples/extensions/), themes (docs/themes.md), skills (docs/skills.md), prompt templates (docs/prompt-templates.md), TUI components (docs/tui.md), keybindings (docs/keybindings.md), SDK integrations (docs/sdk.md), custom providers (docs/custom-provider.md), adding models (docs/models.md), pi packages (docs/packages.md)
- When working on pi topics, read the docs and examples, and follow .md cross-references before implementing
- Always read pi .md files completely and follow links to related docs (e.g., tui.md for TUI API details)`;

 if (appendSection) {
  prompt += appendSection;
 }

 // Append project context files
 if (contextFiles.length > 0) {
  prompt += "\n\n# Project Context\n\n";
  prompt += "Project-specific instructions and guidelines:\n\n";
  for (const { path: filePath, content } of contextFiles) {
   prompt += `## ${filePath}\n\n${content}\n\n`;
  }
 }

 // Append skills section (only if read tool is available)
 if (hasRead && skills.length > 0) {
  prompt += formatSkillsForPrompt(skills);
 }

 // Add date and working directory last
 prompt += `\nCurrent date: ${date}`;
 prompt += `\nCurrent working directory: ${promptCwd}`;

 return prompt;
}

```

### `packages/coding-agent/src/core/prompt-templates.ts`

```ts
import { existsSync, readdirSync, readFileSync, statSync } from "fs";
import { homedir } from "os";
import { basename, dirname, isAbsolute, join, resolve, sep } from "path";
import { CONFIG_DIR_NAME, getPromptsDir } from "../config.js";
import { parseFrontmatter } from "../utils/frontmatter.js";
import { createSyntheticSourceInfo, type SourceInfo } from "./source-info.js";

/**
 * Represents a prompt template loaded from a markdown file
 */
export interface PromptTemplate {
 name: string;
 description: string;
 argumentHint?: string;
 content: string;
 sourceInfo: SourceInfo;
 filePath: string; // Absolute path to the template file
}

/**
 * Parse command arguments respecting quoted strings (bash-style)
 * Returns array of arguments
 */
export function parseCommandArgs(argsString: string): string[] {
 const args: string[] = [];
 let current = "";
 let inQuote: string | null = null;

 for (let i = 0; i < argsString.length; i++) {
  const char = argsString[i];

  if (inQuote) {
   if (char === inQuote) {
    inQuote = null;
   } else {
    current += char;
   }
  } else if (char === '"' || char === "'") {
   inQuote = char;
  } else if (char === " " || char === "\t") {
   if (current) {
    args.push(current);
    current = "";
   }
  } else {
   current += char;
  }
 }

 if (current) {
  args.push(current);
 }

 return args;
}

/**
 * Substitute argument placeholders in template content
 * Supports:
 * - $1, $2, ... for positional args
 * - $@ and $ARGUMENTS for all args
 * - ${@:N} for args from Nth onwards (bash-style slicing)
 * - ${@:N:L} for L args starting from Nth
 *
 * Note: Replacement happens on the template string only. Argument values
 * containing patterns like $1, $@, or $ARGUMENTS are NOT recursively substituted.
 */
export function substituteArgs(content: string, args: string[]): string {
 let result = content;

 // Replace $1, $2, etc. with positional args FIRST (before wildcards)
 // This prevents wildcard replacement values containing $<digit> patterns from being re-substituted
 result = result.replace(/\$(\d+)/g, (_, num) => {
  const index = parseInt(num, 10) - 1;
  return args[index] ?? "";
 });

 // Replace ${@:start} or ${@:start:length} with sliced args (bash-style)
 // Process BEFORE simple $@ to avoid conflicts
 result = result.replace(/\$\{@:(\d+)(?::(\d+))?\}/g, (_, startStr, lengthStr) => {
  let start = parseInt(startStr, 10) - 1; // Convert to 0-indexed (user provides 1-indexed)
  // Treat 0 as 1 (bash convention: args start at 1)
  if (start < 0) start = 0;

  if (lengthStr) {
   const length = parseInt(lengthStr, 10);
   return args.slice(start, start + length).join(" ");
  }
  return args.slice(start).join(" ");
 });

 // Pre-compute all args joined (optimization)
 const allArgs = args.join(" ");

 // Replace $ARGUMENTS with all args joined (new syntax, aligns with Claude, Codex, OpenCode)
 result = result.replace(/\$ARGUMENTS/g, allArgs);

 // Replace $@ with all args joined (existing syntax)
 result = result.replace(/\$@/g, allArgs);

 return result;
}

function loadTemplateFromFile(filePath: string, sourceInfo: SourceInfo): PromptTemplate | null {
 try {
  const rawContent = readFileSync(filePath, "utf-8");
  const { frontmatter, body } = parseFrontmatter<Record<string, string>>(rawContent);

  const name = basename(filePath).replace(/\.md$/, "");

  // Get description from frontmatter or first non-empty line
  let description = frontmatter.description || "";
  if (!description) {
   const firstLine = body.split("\n").find((line) => line.trim());
   if (firstLine) {
    // Truncate if too long
    description = firstLine.slice(0, 60);
    if (firstLine.length > 60) description += "...";
   }
  }

  return {
   name,
   description,
   ...(frontmatter["argument-hint"] && { argumentHint: frontmatter["argument-hint"] }),
   content: body,
   sourceInfo,
   filePath,
  };
 } catch {
  return null;
 }
}

/**
 * Scan a directory for .md files (non-recursive) and load them as prompt templates.
 */
function loadTemplatesFromDir(dir: string, getSourceInfo: (filePath: string) => SourceInfo): PromptTemplate[] {
 const templates: PromptTemplate[] = [];

 if (!existsSync(dir)) {
  return templates;
 }

 try {
  const entries = readdirSync(dir, { withFileTypes: true });

  for (const entry of entries) {
   const fullPath = join(dir, entry.name);

   // For symlinks, check if they point to a file
   let isFile = entry.isFile();
   if (entry.isSymbolicLink()) {
    try {
     const stats = statSync(fullPath);
     isFile = stats.isFile();
    } catch {
     // Broken symlink, skip it
     continue;
    }
   }

   if (isFile && entry.name.endsWith(".md")) {
    const template = loadTemplateFromFile(fullPath, getSourceInfo(fullPath));
    if (template) {
     templates.push(template);
    }
   }
  }
 } catch {
  return templates;
 }

 return templates;
}

export interface LoadPromptTemplatesOptions {
 /** Working directory for project-local templates. Default: process.cwd() */
 cwd?: string;
 /** Agent config directory for global templates. Default: from getPromptsDir() */
 agentDir?: string;
 /** Explicit prompt template paths (files or directories) */
 promptPaths?: string[];
 /** Include default prompt directories. Default: true */
 includeDefaults?: boolean;
}

function normalizePath(input: string): string {
 const trimmed = input.trim();
 if (trimmed === "~") return homedir();
 if (trimmed.startsWith("~/")) return join(homedir(), trimmed.slice(2));
 if (trimmed.startsWith("~")) return join(homedir(), trimmed.slice(1));
 return trimmed;
}

function resolvePromptPath(p: string, cwd: string): string {
 const normalized = normalizePath(p);
 return isAbsolute(normalized) ? normalized : resolve(cwd, normalized);
}

/**
 * Load all prompt templates from:
 * 1. Global: agentDir/prompts/
 * 2. Project: cwd/{CONFIG_DIR_NAME}/prompts/
 * 3. Explicit prompt paths
 */
export function loadPromptTemplates(options: LoadPromptTemplatesOptions = {}): PromptTemplate[] {
 const resolvedCwd = options.cwd ?? process.cwd();
 const resolvedAgentDir = options.agentDir ?? getPromptsDir();
 const promptPaths = options.promptPaths ?? [];
 const includeDefaults = options.includeDefaults ?? true;

 const templates: PromptTemplate[] = [];

 const globalPromptsDir = options.agentDir ? join(options.agentDir, "prompts") : resolvedAgentDir;
 const projectPromptsDir = resolve(resolvedCwd, CONFIG_DIR_NAME, "prompts");

 const isUnderPath = (target: string, root: string): boolean => {
  const normalizedRoot = resolve(root);
  if (target === normalizedRoot) {
   return true;
  }
  const prefix = normalizedRoot.endsWith(sep) ? normalizedRoot : `${normalizedRoot}${sep}`;
  return target.startsWith(prefix);
 };

 const getSourceInfo = (resolvedPath: string): SourceInfo => {
  if (isUnderPath(resolvedPath, globalPromptsDir)) {
   return createSyntheticSourceInfo(resolvedPath, {
    source: "local",
    scope: "user",
    baseDir: globalPromptsDir,
   });
  }
  if (isUnderPath(resolvedPath, projectPromptsDir)) {
   return createSyntheticSourceInfo(resolvedPath, {
    source: "local",
    scope: "project",
    baseDir: projectPromptsDir,
   });
  }
  return createSyntheticSourceInfo(resolvedPath, {
   source: "local",
   baseDir: statSync(resolvedPath).isDirectory() ? resolvedPath : dirname(resolvedPath),
  });
 };

 if (includeDefaults) {
  templates.push(...loadTemplatesFromDir(globalPromptsDir, getSourceInfo));
  templates.push(...loadTemplatesFromDir(projectPromptsDir, getSourceInfo));
 }

 // 3. Load explicit prompt paths
 for (const rawPath of promptPaths) {
  const resolvedPath = resolvePromptPath(rawPath, resolvedCwd);
  if (!existsSync(resolvedPath)) {
   continue;
  }

  try {
   const stats = statSync(resolvedPath);
   if (stats.isDirectory()) {
    templates.push(...loadTemplatesFromDir(resolvedPath, getSourceInfo));
   } else if (stats.isFile() && resolvedPath.endsWith(".md")) {
    const template = loadTemplateFromFile(resolvedPath, getSourceInfo(resolvedPath));
    if (template) {
     templates.push(template);
    }
   }
  } catch {
   // Ignore read failures
  }
 }

 return templates;
}

/**
 * Expand a prompt template if it matches a template name.
 * Returns the expanded content or the original text if not a template.
 */
export function expandPromptTemplate(text: string, templates: PromptTemplate[]): string {
 if (!text.startsWith("/")) return text;

 const spaceIndex = text.indexOf(" ");
 const templateName = spaceIndex === -1 ? text.slice(1) : text.slice(1, spaceIndex);
 const argsString = spaceIndex === -1 ? "" : text.slice(spaceIndex + 1);

 const template = templates.find((t) => t.name === templateName);
 if (template) {
  const args = parseCommandArgs(argsString);
  return substituteArgs(template.content, args);
 }

 return text;
}

```

### `packages/agent/src/agent-loop.ts`

```ts
/**
 * Agent loop that works with AgentMessage throughout.
 * Transforms to Message[] only at the LLM call boundary.
 */

import {
 type AssistantMessage,
 type Context,
 EventStream,
 streamSimple,
 type ToolResultMessage,
 validateToolArguments,
} from "@mariozechner/pi-ai";
import type {
 AgentContext,
 AgentEvent,
 AgentLoopConfig,
 AgentMessage,
 AgentTool,
 AgentToolCall,
 AgentToolResult,
 StreamFn,
} from "./types.js";

export type AgentEventSink = (event: AgentEvent) => Promise<void> | void;

/**
 * Start an agent loop with a new prompt message.
 * The prompt is added to the context and events are emitted for it.
 */
export function agentLoop(
 prompts: AgentMessage[],
 context: AgentContext,
 config: AgentLoopConfig,
 signal?: AbortSignal,
 streamFn?: StreamFn,
): EventStream<AgentEvent, AgentMessage[]> {
 const stream = createAgentStream();

 void runAgentLoop(
  prompts,
  context,
  config,
  async (event) => {
   stream.push(event);
  },
  signal,
  streamFn,
 ).then((messages) => {
  stream.end(messages);
 });

 return stream;
}

/**
 * Continue an agent loop from the current context without adding a new message.
 * Used for retries - context already has user message or tool results.
 *
 * **Important:** The last message in context must convert to a `user` or `toolResult` message
 * via `convertToLlm`. If it doesn't, the LLM provider will reject the request.
 * This cannot be validated here since `convertToLlm` is only called once per turn.
 */
export function agentLoopContinue(
 context: AgentContext,
 config: AgentLoopConfig,
 signal?: AbortSignal,
 streamFn?: StreamFn,
): EventStream<AgentEvent, AgentMessage[]> {
 if (context.messages.length === 0) {
  throw new Error("Cannot continue: no messages in context");
 }

 if (context.messages[context.messages.length - 1].role === "assistant") {
  throw new Error("Cannot continue from message role: assistant");
 }

 const stream = createAgentStream();

 void runAgentLoopContinue(
  context,
  config,
  async (event) => {
   stream.push(event);
  },
  signal,
  streamFn,
 ).then((messages) => {
  stream.end(messages);
 });

 return stream;
}

export async function runAgentLoop(
 prompts: AgentMessage[],
 context: AgentContext,
 config: AgentLoopConfig,
 emit: AgentEventSink,
 signal?: AbortSignal,
 streamFn?: StreamFn,
): Promise<AgentMessage[]> {
 const newMessages: AgentMessage[] = [...prompts];
 const currentContext: AgentContext = {
  ...context,
  messages: [...context.messages, ...prompts],
 };

 await emit({ type: "agent_start" });
 await emit({ type: "turn_start" });
 for (const prompt of prompts) {
  await emit({ type: "message_start", message: prompt });
  await emit({ type: "message_end", message: prompt });
 }

 await runLoop(currentContext, newMessages, config, signal, emit, streamFn);
 return newMessages;
}

export async function runAgentLoopContinue(
 context: AgentContext,
 config: AgentLoopConfig,
 emit: AgentEventSink,
 signal?: AbortSignal,
 streamFn?: StreamFn,
): Promise<AgentMessage[]> {
 if (context.messages.length === 0) {
  throw new Error("Cannot continue: no messages in context");
 }

 if (context.messages[context.messages.length - 1].role === "assistant") {
  throw new Error("Cannot continue from message role: assistant");
 }

 const newMessages: AgentMessage[] = [];
 const currentContext: AgentContext = { ...context };

 await emit({ type: "agent_start" });
 await emit({ type: "turn_start" });

 await runLoop(currentContext, newMessages, config, signal, emit, streamFn);
 return newMessages;
}

function createAgentStream(): EventStream<AgentEvent, AgentMessage[]> {
 return new EventStream<AgentEvent, AgentMessage[]>(
  (event: AgentEvent) => event.type === "agent_end",
  (event: AgentEvent) => (event.type === "agent_end" ? event.messages : []),
 );
}

/**
 * Main loop logic shared by agentLoop and agentLoopContinue.
 */
async function runLoop(
 currentContext: AgentContext,
 newMessages: AgentMessage[],
 config: AgentLoopConfig,
 signal: AbortSignal | undefined,
 emit: AgentEventSink,
 streamFn?: StreamFn,
): Promise<void> {
 let firstTurn = true;
 // Check for steering messages at start (user may have typed while waiting)
 let pendingMessages: AgentMessage[] = (await config.getSteeringMessages?.()) || [];

 // Outer loop: continues when queued follow-up messages arrive after agent would stop
 while (true) {
  let hasMoreToolCalls = true;

  // Inner loop: process tool calls and steering messages
  while (hasMoreToolCalls || pendingMessages.length > 0) {
   if (!firstTurn) {
    await emit({ type: "turn_start" });
   } else {
    firstTurn = false;
   }

   // Process pending messages (inject before next assistant response)
   if (pendingMessages.length > 0) {
    for (const message of pendingMessages) {
     await emit({ type: "message_start", message });
     await emit({ type: "message_end", message });
     currentContext.messages.push(message);
     newMessages.push(message);
    }
    pendingMessages = [];
   }

   // Stream assistant response
   const message = await streamAssistantResponse(currentContext, config, signal, emit, streamFn);
   newMessages.push(message);

   if (message.stopReason === "error" || message.stopReason === "aborted") {
    await emit({ type: "turn_end", message, toolResults: [] });
    await emit({ type: "agent_end", messages: newMessages });
    return;
   }

   // Check for tool calls
   const toolCalls = message.content.filter((c) => c.type === "toolCall");
   hasMoreToolCalls = toolCalls.length > 0;

   const toolResults: ToolResultMessage[] = [];
   if (hasMoreToolCalls) {
    toolResults.push(...(await executeToolCalls(currentContext, message, config, signal, emit)));

    for (const result of toolResults) {
     currentContext.messages.push(result);
     newMessages.push(result);
    }
   }

   await emit({ type: "turn_end", message, toolResults });

   pendingMessages = (await config.getSteeringMessages?.()) || [];
  }

  // Agent would stop here. Check for follow-up messages.
  const followUpMessages = (await config.getFollowUpMessages?.()) || [];
  if (followUpMessages.length > 0) {
   // Set as pending so inner loop processes them
   pendingMessages = followUpMessages;
   continue;
  }

  // No more messages, exit
  break;
 }

 await emit({ type: "agent_end", messages: newMessages });
}

/**
 * Stream an assistant response from the LLM.
 * This is where AgentMessage[] gets transformed to Message[] for the LLM.
 */
async function streamAssistantResponse(
 context: AgentContext,
 config: AgentLoopConfig,
 signal: AbortSignal | undefined,
 emit: AgentEventSink,
 streamFn?: StreamFn,
): Promise<AssistantMessage> {
 // Apply context transform if configured (AgentMessage[] → AgentMessage[])
 let messages = context.messages;
 if (config.transformContext) {
  messages = await config.transformContext(messages, signal);
 }

 // Convert to LLM-compatible messages (AgentMessage[] → Message[])
 const llmMessages = await config.convertToLlm(messages);

 // Build LLM context
 const llmContext: Context = {
  systemPrompt: context.systemPrompt,
  messages: llmMessages,
  tools: context.tools,
 };

 const streamFunction = streamFn || streamSimple;

 // Resolve API key (important for expiring tokens)
 const resolvedApiKey =
  (config.getApiKey ? await config.getApiKey(config.model.provider) : undefined) || config.apiKey;

 const response = await streamFunction(config.model, llmContext, {
  ...config,
  apiKey: resolvedApiKey,
  signal,
 });

 let partialMessage: AssistantMessage | null = null;
 let addedPartial = false;

 for await (const event of response) {
  switch (event.type) {
   case "start":
    partialMessage = event.partial;
    context.messages.push(partialMessage);
    addedPartial = true;
    await emit({ type: "message_start", message: { ...partialMessage } });
    break;

   case "text_start":
   case "text_delta":
   case "text_end":
   case "thinking_start":
   case "thinking_delta":
   case "thinking_end":
   case "toolcall_start":
   case "toolcall_delta":
   case "toolcall_end":
    if (partialMessage) {
     partialMessage = event.partial;
     context.messages[context.messages.length - 1] = partialMessage;
     await emit({
      type: "message_update",
      assistantMessageEvent: event,
      message: { ...partialMessage },
     });
    }
    break;

   case "done":
   case "error": {
    const finalMessage = await response.result();
    if (addedPartial) {
     context.messages[context.messages.length - 1] = finalMessage;
    } else {
     context.messages.push(finalMessage);
    }
    if (!addedPartial) {
     await emit({ type: "message_start", message: { ...finalMessage } });
    }
    await emit({ type: "message_end", message: finalMessage });
    return finalMessage;
   }
  }
 }

 const finalMessage = await response.result();
 if (addedPartial) {
  context.messages[context.messages.length - 1] = finalMessage;
 } else {
  context.messages.push(finalMessage);
  await emit({ type: "message_start", message: { ...finalMessage } });
 }
 await emit({ type: "message_end", message: finalMessage });
 return finalMessage;
}

/**
 * Execute tool calls from an assistant message.
 */
async function executeToolCalls(
 currentContext: AgentContext,
 assistantMessage: AssistantMessage,
 config: AgentLoopConfig,
 signal: AbortSignal | undefined,
 emit: AgentEventSink,
): Promise<ToolResultMessage[]> {
 const toolCalls = assistantMessage.content.filter((c) => c.type === "toolCall");
 const hasSequentialToolCall = toolCalls.some(
  (tc) => currentContext.tools?.find((t) => t.name === tc.name)?.executionMode === "sequential",
 );
 if (config.toolExecution === "sequential" || hasSequentialToolCall) {
  return executeToolCallsSequential(currentContext, assistantMessage, toolCalls, config, signal, emit);
 }
 return executeToolCallsParallel(currentContext, assistantMessage, toolCalls, config, signal, emit);
}

async function executeToolCallsSequential(
 currentContext: AgentContext,
 assistantMessage: AssistantMessage,
 toolCalls: AgentToolCall[],
 config: AgentLoopConfig,
 signal: AbortSignal | undefined,
 emit: AgentEventSink,
): Promise<ToolResultMessage[]> {
 const results: ToolResultMessage[] = [];

 for (const toolCall of toolCalls) {
  await emit({
   type: "tool_execution_start",
   toolCallId: toolCall.id,
   toolName: toolCall.name,
   args: toolCall.arguments,
  });

  const preparation = await prepareToolCall(currentContext, assistantMessage, toolCall, config, signal);
  if (preparation.kind === "immediate") {
   results.push(await emitToolCallOutcome(toolCall, preparation.result, preparation.isError, emit));
  } else {
   const executed = await executePreparedToolCall(preparation, signal, emit);
   results.push(
    await finalizeExecutedToolCall(
     currentContext,
     assistantMessage,
     preparation,
     executed,
     config,
     signal,
     emit,
    ),
   );
  }
 }

 return results;
}

async function executeToolCallsParallel(
 currentContext: AgentContext,
 assistantMessage: AssistantMessage,
 toolCalls: AgentToolCall[],
 config: AgentLoopConfig,
 signal: AbortSignal | undefined,
 emit: AgentEventSink,
): Promise<ToolResultMessage[]> {
 const results: ToolResultMessage[] = [];
 const runnableCalls: PreparedToolCall[] = [];

 for (const toolCall of toolCalls) {
  await emit({
   type: "tool_execution_start",
   toolCallId: toolCall.id,
   toolName: toolCall.name,
   args: toolCall.arguments,
  });

  const preparation = await prepareToolCall(currentContext, assistantMessage, toolCall, config, signal);
  if (preparation.kind === "immediate") {
   results.push(await emitToolCallOutcome(toolCall, preparation.result, preparation.isError, emit));
  } else {
   runnableCalls.push(preparation);
  }
 }

 const runningCalls = runnableCalls.map((prepared) => ({
  prepared,
  execution: executePreparedToolCall(prepared, signal, emit),
 }));

 for (const running of runningCalls) {
  const executed = await running.execution;
  results.push(
   await finalizeExecutedToolCall(
    currentContext,
    assistantMessage,
    running.prepared,
    executed,
    config,
    signal,
    emit,
   ),
  );
 }

 return results;
}

type PreparedToolCall = {
 kind: "prepared";
 toolCall: AgentToolCall;
 tool: AgentTool<any>;
 args: unknown;
};

type ImmediateToolCallOutcome = {
 kind: "immediate";
 result: AgentToolResult<any>;
 isError: boolean;
};

type ExecutedToolCallOutcome = {
 result: AgentToolResult<any>;
 isError: boolean;
};

function prepareToolCallArguments(tool: AgentTool<any>, toolCall: AgentToolCall): AgentToolCall {
 if (!tool.prepareArguments) {
  return toolCall;
 }
 const preparedArguments = tool.prepareArguments(toolCall.arguments);
 if (preparedArguments === toolCall.arguments) {
  return toolCall;
 }
 return {
  ...toolCall,
  arguments: preparedArguments as Record<string, any>,
 };
}

async function prepareToolCall(
 currentContext: AgentContext,
 assistantMessage: AssistantMessage,
 toolCall: AgentToolCall,
 config: AgentLoopConfig,
 signal: AbortSignal | undefined,
): Promise<PreparedToolCall | ImmediateToolCallOutcome> {
 const tool = currentContext.tools?.find((t) => t.name === toolCall.name);
 if (!tool) {
  return {
   kind: "immediate",
   result: createErrorToolResult(`Tool ${toolCall.name} not found`),
   isError: true,
  };
 }

 try {
  const preparedToolCall = prepareToolCallArguments(tool, toolCall);
  const validatedArgs = validateToolArguments(tool, preparedToolCall);
  if (config.beforeToolCall) {
   const beforeResult = await config.beforeToolCall(
    {
     assistantMessage,
     toolCall,
     args: validatedArgs,
     context: currentContext,
    },
    signal,
   );
   if (beforeResult?.block) {
    return {
     kind: "immediate",
     result: createErrorToolResult(beforeResult.reason || "Tool execution was blocked"),
     isError: true,
    };
   }
  }
  return {
   kind: "prepared",
   toolCall,
   tool,
   args: validatedArgs,
  };
 } catch (error) {
  return {
   kind: "immediate",
   result: createErrorToolResult(error instanceof Error ? error.message : String(error)),
   isError: true,
  };
 }
}

async function executePreparedToolCall(
 prepared: PreparedToolCall,
 signal: AbortSignal | undefined,
 emit: AgentEventSink,
): Promise<ExecutedToolCallOutcome> {
 const updateEvents: Promise<void>[] = [];

 try {
  const result = await prepared.tool.execute(
   prepared.toolCall.id,
   prepared.args as never,
   signal,
   (partialResult) => {
    updateEvents.push(
     Promise.resolve(
      emit({
       type: "tool_execution_update",
       toolCallId: prepared.toolCall.id,
       toolName: prepared.toolCall.name,
       args: prepared.toolCall.arguments,
       partialResult,
      }),
     ),
    );
   },
  );
  await Promise.all(updateEvents);
  return { result, isError: false };
 } catch (error) {
  await Promise.all(updateEvents);
  return {
   result: createErrorToolResult(error instanceof Error ? error.message : String(error)),
   isError: true,
  };
 }
}

async function finalizeExecutedToolCall(
 currentContext: AgentContext,
 assistantMessage: AssistantMessage,
 prepared: PreparedToolCall,
 executed: ExecutedToolCallOutcome,
 config: AgentLoopConfig,
 signal: AbortSignal | undefined,
 emit: AgentEventSink,
): Promise<ToolResultMessage> {
 let result = executed.result;
 let isError = executed.isError;

 if (config.afterToolCall) {
  try {
   const afterResult = await config.afterToolCall(
    {
     assistantMessage,
     toolCall: prepared.toolCall,
     args: prepared.args,
     result,
     isError,
     context: currentContext,
    },
    signal,
   );
   if (afterResult) {
    result = {
     content: afterResult.content ?? result.content,
     details: afterResult.details ?? result.details,
    };
    isError = afterResult.isError ?? isError;
   }
  } catch (error) {
   result = createErrorToolResult(error instanceof Error ? error.message : String(error));
   isError = true;
  }
 }

 return await emitToolCallOutcome(prepared.toolCall, result, isError, emit);
}

function createErrorToolResult(message: string): AgentToolResult<any> {
 return {
  content: [{ type: "text", text: message }],
  details: {},
 };
}

async function emitToolCallOutcome(
 toolCall: AgentToolCall,
 result: AgentToolResult<any>,
 isError: boolean,
 emit: AgentEventSink,
): Promise<ToolResultMessage> {
 await emit({
  type: "tool_execution_end",
  toolCallId: toolCall.id,
  toolName: toolCall.name,
  result,
  isError,
 });

 const toolResultMessage: ToolResultMessage = {
  role: "toolResult",
  toolCallId: toolCall.id,
  toolName: toolCall.name,
  content: result.content,
  details: result.details,
  isError,
  timestamp: Date.now(),
 };

 await emit({ type: "message_start", message: toolResultMessage });
 await emit({ type: "message_end", message: toolResultMessage });
 return toolResultMessage;
}

```

### `packages/ai/src/stream.ts`

```ts
import "./providers/register-builtins.js";

import { getApiProvider } from "./api-registry.js";
import type {
 Api,
 AssistantMessage,
 AssistantMessageEventStream,
 Context,
 Model,
 ProviderStreamOptions,
 SimpleStreamOptions,
 StreamOptions,
} from "./types.js";

export { getEnvApiKey } from "./env-api-keys.js";

function resolveApiProvider(api: Api) {
 const provider = getApiProvider(api);
 if (!provider) {
  throw new Error(`No API provider registered for api: ${api}`);
 }
 return provider;
}

export function stream<TApi extends Api>(
 model: Model<TApi>,
 context: Context,
 options?: ProviderStreamOptions,
): AssistantMessageEventStream {
 const provider = resolveApiProvider(model.api);
 return provider.stream(model, context, options as StreamOptions);
}

export async function complete<TApi extends Api>(
 model: Model<TApi>,
 context: Context,
 options?: ProviderStreamOptions,
): Promise<AssistantMessage> {
 const s = stream(model, context, options);
 return s.result();
}

export function streamSimple<TApi extends Api>(
 model: Model<TApi>,
 context: Context,
 options?: SimpleStreamOptions,
): AssistantMessageEventStream {
 const provider = resolveApiProvider(model.api);
 return provider.streamSimple(model, context, options);
}

export async function completeSimple<TApi extends Api>(
 model: Model<TApi>,
 context: Context,
 options?: SimpleStreamOptions,
): Promise<AssistantMessage> {
 const s = streamSimple(model, context, options);
 return s.result();
}

```

### `packages/ai/src/models.ts`

```ts
import { MODELS } from "./models.generated.js";
import type { Api, KnownProvider, Model, Usage } from "./types.js";

const modelRegistry: Map<string, Map<string, Model<Api>>> = new Map();

// Initialize registry from MODELS on module load
for (const [provider, models] of Object.entries(MODELS)) {
 const providerModels = new Map<string, Model<Api>>();
 for (const [id, model] of Object.entries(models)) {
  providerModels.set(id, model as Model<Api>);
 }
 modelRegistry.set(provider, providerModels);
}

type ModelApi<
 TProvider extends KnownProvider,
 TModelId extends keyof (typeof MODELS)[TProvider],
> = (typeof MODELS)[TProvider][TModelId] extends { api: infer TApi } ? (TApi extends Api ? TApi : never) : never;

export function getModel<TProvider extends KnownProvider, TModelId extends keyof (typeof MODELS)[TProvider]>(
 provider: TProvider,
 modelId: TModelId,
): Model<ModelApi<TProvider, TModelId>> {
 const providerModels = modelRegistry.get(provider);
 return providerModels?.get(modelId as string) as Model<ModelApi<TProvider, TModelId>>;
}

export function getProviders(): KnownProvider[] {
 return Array.from(modelRegistry.keys()) as KnownProvider[];
}

export function getModels<TProvider extends KnownProvider>(
 provider: TProvider,
): Model<ModelApi<TProvider, keyof (typeof MODELS)[TProvider]>>[] {
 const models = modelRegistry.get(provider);
 return models ? (Array.from(models.values()) as Model<ModelApi<TProvider, keyof (typeof MODELS)[TProvider]>>[]) : [];
}

export function calculateCost<TApi extends Api>(model: Model<TApi>, usage: Usage): Usage["cost"] {
 usage.cost.input = (model.cost.input / 1000000) * usage.input;
 usage.cost.output = (model.cost.output / 1000000) * usage.output;
 usage.cost.cacheRead = (model.cost.cacheRead / 1000000) * usage.cacheRead;
 usage.cost.cacheWrite = (model.cost.cacheWrite / 1000000) * usage.cacheWrite;
 usage.cost.total = usage.cost.input + usage.cost.output + usage.cost.cacheRead + usage.cost.cacheWrite;
 return usage.cost;
}

/**
 * Check if a model supports xhigh thinking level.
 *
 * Supported today:
 * - GPT-5.2 / GPT-5.3 / GPT-5.4 model families
 * - Opus 4.6+ models (xhigh maps to adaptive effort "max" on Anthropic-compatible providers)
 */
export function supportsXhigh<TApi extends Api>(model: Model<TApi>): boolean {
 if (model.id.includes("gpt-5.2") || model.id.includes("gpt-5.3") || model.id.includes("gpt-5.4")) {
  return true;
 }

 if (
  model.id.includes("opus-4-6") ||
  model.id.includes("opus-4.6") ||
  model.id.includes("opus-4-7") ||
  model.id.includes("opus-4.7")
 ) {
  return true;
 }

 return false;
}

/**
 * Check if two models are equal by comparing both their id and provider.
 * Returns false if either model is null or undefined.
 */
export function modelsAreEqual<TApi extends Api>(
 a: Model<TApi> | null | undefined,
 b: Model<TApi> | null | undefined,
): boolean {
 if (!a || !b) return false;
 return a.id === b.id && a.provider === b.provider;
}

```
