# badlogic/pi-mono research: VS Code proxy, github.dev/vscode.dev auth context, GitHub device flow

## Scope and method

This document analyzes `badlogic/pi-mono` authentication/proxy behavior with focus on:

- GitHub OAuth device flow and Copilot token exchange
- Proxy routing strategy (browser CORS proxy + server proxy stream)
- Browser-hosted auth context implications for `github.dev` / `vscode.dev`

Primary repo sources were fetched via GitHub MCP file-content API (see links throughout), plus official web documentation for VS Code web/proxy and GitHub OAuth device flow.

---

## Research findings

### 1) GitHub device flow in `pi-mono` is implemented directly in `github-copilot.ts`

Source:  

- <https://github.com/badlogic/pi-mono/blob/main/packages/ai/src/utils/oauth/github-copilot.ts>  
- <https://github.com/badlogic/pi-mono/blob/main/packages/ai/test/github-copilot-oauth.test.ts>

Key findings:

- Uses GitHub device endpoints:
  - `POST https://<domain>/login/device/code`
  - `POST https://<domain>/login/oauth/access_token`
- Supports both `github.com` and enterprise domains (normalizes input domain).
- Polling logic waits before first poll and increases delay on `slow_down` responses using multipliers.
- Exchanges GitHub access token for Copilot token at:
  - `https://api.<domain>/copilot_internal/v2/token`
- Parses `proxy-ep` from Copilot token to derive API base URL (`proxy.* -> api.*`).
- Test coverage explicitly validates polling timing and `slow_down` timeout behavior.

This closely aligns with GitHub official OAuth device flow docs:

- <https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps#device-flow>

### 2) Proxy behavior is split between browser CORS proxy routing and server-side proxy streaming

Sources:  

- <https://github.com/badlogic/pi-mono/blob/main/packages/web-ui/src/utils/proxy-utils.ts>  
- <https://github.com/badlogic/pi-mono/blob/main/packages/web-ui/src/dialogs/SettingsDialog.ts>  
- <https://github.com/badlogic/pi-mono/blob/main/packages/agent/src/proxy.ts>

Key findings:

- Browser UI has centralized policy (`shouldUseProxyForProvider`) determining which providers require proxy.
  - Always proxy: `zai`, `openai-codex`
  - Conditional proxy: `anthropic` OAuth-style key patterns (`sk-ant-oat...` or JSON-like `{...}`)
  - No proxy by default for common providers (`openai`, `google`, `github-copilot`, etc.)
- Browser proxy URL is user-configured (`proxy.enabled`, `proxy.url`) in settings storage.
- Proxy URL rewrite format is:
  - `<proxy-url>/?url=<encoded-target-base-url>`
- Separate server proxy stream implementation posts to:
  - `<proxyUrl>/api/stream` with bearer `authToken`
  - Streams event frames and reconstructs partial assistant message client-side.

### 3) Auth token storage and browser auth context implications

Sources:  

- <https://github.com/badlogic/pi-mono/blob/main/packages/web-ui/src/utils/auth-token.ts>  
- <https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/src/core/auth-storage.ts>  
- Official docs listed below

Key findings:

- `packages/web-ui/src/utils/auth-token.ts` stores auth token in `localStorage` key `auth-token`.
- `packages/coding-agent/src/core/auth-storage.ts` stores credentials in `auth.json` with locking for safe multi-process refresh.
- Repository code search found **no explicit `github.dev` or `vscode.dev` branch logic** in analyzed auth/proxy files.

Implication for `github.dev` / `vscode.dev`:

- Since browser storage is origin-scoped, token persistence/visibility is tied to each web origin context.
- `github.dev` docs explicitly describe browser-local storage behavior and mention credentials from GitHub auth flow as locally stored non-repo data.
- VS Code network docs note `vscode.dev/redirect` is used as auth/login fallback for GitHub/Microsoft sign-in flows.

Relevant docs:

- <https://docs.github.com/en/codespaces/the-githubdev-web-based-editor>
- <https://code.visualstudio.com/docs/editor/vscode-web>
- <https://code.visualstudio.com/docs/setup/network>

### 4) Availability check for required files

Required files requested were all available and fetched successfully:

- `packages/ai/src/utils/oauth/github-copilot.ts` ✅
- `packages/coding-agent/src/core/auth-storage.ts` ✅
- `packages/web-ui/src/utils/auth-token.ts` ✅
- `packages/agent/src/proxy.ts` ✅
- `packages/web-ui/src/utils/proxy-utils.ts` ✅
- `packages/web-ui/src/dialogs/SettingsDialog.ts` ✅

Unavailable required files: **None**.

---

## Official web docs cited

- GitHub OAuth app authorization (includes device flow):  
  <https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps#device-flow>
- github.dev web-based editor docs:  
  <https://docs.github.com/en/codespaces/the-githubdev-web-based-editor>
- VS Code for the Web (`vscode.dev`) docs:  
  <https://code.visualstudio.com/docs/editor/vscode-web>
- VS Code network/proxy docs:  
  <https://code.visualstudio.com/docs/setup/network>

---

## Verbatim source code appendix

## File: `packages/ai/src/utils/oauth/github-copilot.ts`

Source: <https://github.com/badlogic/pi-mono/blob/main/packages/ai/src/utils/oauth/github-copilot.ts>

```ts
/**
 * GitHub Copilot OAuth flow
 */

import { getModels } from "../../models.js";
import type { Api, Model } from "../../types.js";
import type { OAuthCredentials, OAuthLoginCallbacks, OAuthProviderInterface } from "./types.js";

type CopilotCredentials = OAuthCredentials & {
 enterpriseUrl?: string;
};

const decode = (s: string) => atob(s);
const CLIENT_ID = decode("SXYxLmI1MDdhMDhjODdlY2ZlOTg=");

const COPILOT_HEADERS = {
 "User-Agent": "GitHubCopilotChat/0.35.0",
 "Editor-Version": "vscode/1.107.0",
 "Editor-Plugin-Version": "copilot-chat/0.35.0",
 "Copilot-Integration-Id": "vscode-chat",
} as const;

const INITIAL_POLL_INTERVAL_MULTIPLIER = 1.2;
const SLOW_DOWN_POLL_INTERVAL_MULTIPLIER = 1.4;

type DeviceCodeResponse = {
 device_code: string;
 user_code: string;
 verification_uri: string;
 interval: number;
 expires_in: number;
};

type DeviceTokenSuccessResponse = {
 access_token: string;
 token_type?: string;
 scope?: string;
};

type DeviceTokenErrorResponse = {
 error: string;
 error_description?: string;
 interval?: number;
};

export function normalizeDomain(input: string): string | null {
 const trimmed = input.trim();
 if (!trimmed) return null;
 try {
  const url = trimmed.includes("://") ? new URL(trimmed) : new URL(`https://${trimmed}`);
  return url.hostname;
 } catch {
  return null;
 }
}

function getUrls(domain: string): {
 deviceCodeUrl: string;
 accessTokenUrl: string;
 copilotTokenUrl: string;
} {
 return {
  deviceCodeUrl: `https://${domain}/login/device/code`,
  accessTokenUrl: `https://${domain}/login/oauth/access_token`,
  copilotTokenUrl: `https://api.${domain}/copilot_internal/v2/token`,
 };
}

/**
 * Parse the proxy-ep from a Copilot token and convert to API base URL.
 * Token format: tid=...;exp=...;proxy-ep=proxy.individual.githubcopilot.com;...
 * Returns API URL like https://api.individual.githubcopilot.com
 */
function getBaseUrlFromToken(token: string): string | null {
 const match = token.match(/proxy-ep=([^;]+)/);
 if (!match) return null;
 const proxyHost = match[1];
 // Convert proxy.xxx to api.xxx
 const apiHost = proxyHost.replace(/^proxy\./, "api.");
 return `https://${apiHost}`;
}

export function getGitHubCopilotBaseUrl(token?: string, enterpriseDomain?: string): string {
 // If we have a token, extract the base URL from proxy-ep
 if (token) {
  const urlFromToken = getBaseUrlFromToken(token);
  if (urlFromToken) return urlFromToken;
 }
 // Fallback for enterprise or if token parsing fails
 if (enterpriseDomain) return `https://copilot-api.${enterpriseDomain}`;
 return "https://api.individual.githubcopilot.com";
}

async function fetchJson(url: string, init: RequestInit): Promise<unknown> {
 const response = await fetch(url, init);
 if (!response.ok) {
  const text = await response.text();
  throw new Error(`${response.status} ${response.statusText}: ${text}`);
 }
 return response.json();
}

async function startDeviceFlow(domain: string): Promise<DeviceCodeResponse> {
 const urls = getUrls(domain);
 const data = await fetchJson(urls.deviceCodeUrl, {
  method: "POST",
  headers: {
   Accept: "application/json",
   "Content-Type": "application/x-www-form-urlencoded",
   "User-Agent": "GitHubCopilotChat/0.35.0",
  },
  body: new URLSearchParams({
   client_id: CLIENT_ID,
   scope: "read:user",
  }),
 });

 if (!data || typeof data !== "object") {
  throw new Error("Invalid device code response");
 }

 const deviceCode = (data as Record<string, unknown>).device_code;
 const userCode = (data as Record<string, unknown>).user_code;
 const verificationUri = (data as Record<string, unknown>).verification_uri;
 const interval = (data as Record<string, unknown>).interval;
 const expiresIn = (data as Record<string, unknown>).expires_in;

 if (
  typeof deviceCode !== "string" ||
  typeof userCode !== "string" ||
  typeof verificationUri !== "string" ||
  typeof interval !== "number" ||
  typeof expiresIn !== "number"
 ) {
  throw new Error("Invalid device code response fields");
 }

 return {
  device_code: deviceCode,
  user_code: userCode,
  verification_uri: verificationUri,
  interval,
  expires_in: expiresIn,
 };
}

/**
 * Sleep that can be interrupted by an AbortSignal
 */
function abortableSleep(ms: number, signal?: AbortSignal): Promise<void> {
 return new Promise((resolve, reject) => {
  if (signal?.aborted) {
   reject(new Error("Login cancelled"));
   return;
  }

  const timeout = setTimeout(resolve, ms);

  signal?.addEventListener(
   "abort",
   () => {
    clearTimeout(timeout);
    reject(new Error("Login cancelled"));
   },
   { once: true },
  );
 });
}

async function pollForGitHubAccessToken(
 domain: string,
 deviceCode: string,
 intervalSeconds: number,
 expiresIn: number,
 signal?: AbortSignal,
) {
 const urls = getUrls(domain);
 const deadline = Date.now() + expiresIn * 1000;
 let intervalMs = Math.max(1000, Math.floor(intervalSeconds * 1000));
 let intervalMultiplier = INITIAL_POLL_INTERVAL_MULTIPLIER;
 let slowDownResponses = 0;

 while (Date.now() < deadline) {
  if (signal?.aborted) {
   throw new Error("Login cancelled");
  }

  const remainingMs = deadline - Date.now();
  const waitMs = Math.min(Math.ceil(intervalMs * intervalMultiplier), remainingMs);
  await abortableSleep(waitMs, signal);

  const raw = await fetchJson(urls.accessTokenUrl, {
   method: "POST",
   headers: {
    Accept: "application/json",
    "Content-Type": "application/x-www-form-urlencoded",
    "User-Agent": "GitHubCopilotChat/0.35.0",
   },
   body: new URLSearchParams({
    client_id: CLIENT_ID,
    device_code: deviceCode,
    grant_type: "urn:ietf:params:oauth:grant-type:device_code",
   }),
  });

  if (raw && typeof raw === "object" && typeof (raw as DeviceTokenSuccessResponse).access_token === "string") {
   return (raw as DeviceTokenSuccessResponse).access_token;
  }

  if (raw && typeof raw === "object" && typeof (raw as DeviceTokenErrorResponse).error === "string") {
   const { error, error_description: description, interval } = raw as DeviceTokenErrorResponse;
   if (error === "authorization_pending") {
    continue;
   }

   if (error === "slow_down") {
    slowDownResponses += 1;
    intervalMs =
     typeof interval === "number" && interval > 0 ? interval * 1000 : Math.max(1000, intervalMs + 5000);
    intervalMultiplier = SLOW_DOWN_POLL_INTERVAL_MULTIPLIER;
    continue;
   }

   const descriptionSuffix = description ? `: ${description}` : "";
   throw new Error(`Device flow failed: ${error}${descriptionSuffix}`);
  }
 }

 if (slowDownResponses > 0) {
  throw new Error(
   "Device flow timed out after one or more slow_down responses. This is often caused by clock drift in WSL or VM environments. Please sync or restart the VM clock and try again.",
  );
 }

 throw new Error("Device flow timed out");
}

/**
 * Refresh GitHub Copilot token
 */
export async function refreshGitHubCopilotToken(
 refreshToken: string,
 enterpriseDomain?: string,
): Promise<OAuthCredentials> {
 const domain = enterpriseDomain || "github.com";
 const urls = getUrls(domain);

 const raw = await fetchJson(urls.copilotTokenUrl, {
  headers: {
   Accept: "application/json",
   Authorization: `Bearer ${refreshToken}`,
   ...COPILOT_HEADERS,
  },
 });

 if (!raw || typeof raw !== "object") {
  throw new Error("Invalid Copilot token response");
 }

 const token = (raw as Record<string, unknown>).token;
 const expiresAt = (raw as Record<string, unknown>).expires_at;

 if (typeof token !== "string" || typeof expiresAt !== "number") {
  throw new Error("Invalid Copilot token response fields");
 }

 return {
  refresh: refreshToken,
  access: token,
  expires: expiresAt * 1000 - 5 * 60 * 1000,
  enterpriseUrl: enterpriseDomain,
 };
}

/**
 * Enable a model for the user's GitHub Copilot account.
 * This is required for some models (like Claude, Grok) before they can be used.
 */
async function enableGitHubCopilotModel(token: string, modelId: string, enterpriseDomain?: string): Promise<boolean> {
 const baseUrl = getGitHubCopilotBaseUrl(token, enterpriseDomain);
 const url = `${baseUrl}/models/${modelId}/policy`;

 try {
  const response = await fetch(url, {
   method: "POST",
   headers: {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
    ...COPILOT_HEADERS,
    "openai-intent": "chat-policy",
    "x-interaction-type": "chat-policy",
   },
   body: JSON.stringify({ state: "enabled" }),
  });
  return response.ok;
 } catch {
  return false;
 }
}

/**
 * Enable all known GitHub Copilot models that may require policy acceptance.
 * Called after successful login to ensure all models are available.
 */
async function enableAllGitHubCopilotModels(
 token: string,
 enterpriseDomain?: string,
 onProgress?: (model: string, success: boolean) => void,
): Promise<void> {
 const models = getModels("github-copilot");
 await Promise.all(
  models.map(async (model) => {
   const success = await enableGitHubCopilotModel(token, model.id, enterpriseDomain);
   onProgress?.(model.id, success);
  }),
 );
}

/**
 * Login with GitHub Copilot OAuth (device code flow)
 *
 * @param options.onAuth - Callback with URL and optional instructions (user code)
 * @param options.onPrompt - Callback to prompt user for input
 * @param options.onProgress - Optional progress callback
 * @param options.signal - Optional AbortSignal for cancellation
 */
export async function loginGitHubCopilot(options: {
 onAuth: (url: string, instructions?: string) => void;
 onPrompt: (prompt: { message: string; placeholder?: string; allowEmpty?: boolean }) => Promise<string>;
 onProgress?: (message: string) => void;
 signal?: AbortSignal;
}): Promise<OAuthCredentials> {
 const input = await options.onPrompt({
  message: "GitHub Enterprise URL/domain (blank for github.com)",
  placeholder: "company.ghe.com",
  allowEmpty: true,
 });

 if (options.signal?.aborted) {
  throw new Error("Login cancelled");
 }

 const trimmed = input.trim();
 const enterpriseDomain = normalizeDomain(input);
 if (trimmed && !enterpriseDomain) {
  throw new Error("Invalid GitHub Enterprise URL/domain");
 }
 const domain = enterpriseDomain || "github.com";

 const device = await startDeviceFlow(domain);
 options.onAuth(device.verification_uri, `Enter code: ${device.user_code}`);

 const githubAccessToken = await pollForGitHubAccessToken(
  domain,
  device.device_code,
  device.interval,
  device.expires_in,
  options.signal,
 );
 const credentials = await refreshGitHubCopilotToken(githubAccessToken, enterpriseDomain ?? undefined);

 // Enable all models after successful login
 options.onProgress?.("Enabling models...");
 await enableAllGitHubCopilotModels(credentials.access, enterpriseDomain ?? undefined);
 return credentials;
}

export const githubCopilotOAuthProvider: OAuthProviderInterface = {
 id: "github-copilot",
 name: "GitHub Copilot",

 async login(callbacks: OAuthLoginCallbacks): Promise<OAuthCredentials> {
  return loginGitHubCopilot({
   onAuth: (url, instructions) => callbacks.onAuth({ url, instructions }),
   onPrompt: callbacks.onPrompt,
   onProgress: callbacks.onProgress,
   signal: callbacks.signal,
  });
 },

 async refreshToken(credentials: OAuthCredentials): Promise<OAuthCredentials> {
  const creds = credentials as CopilotCredentials;
  return refreshGitHubCopilotToken(creds.refresh, creds.enterpriseUrl);
 },

 getApiKey(credentials: OAuthCredentials): string {
  return credentials.access;
 },

 modifyModels(models: Model<Api>[], credentials: OAuthCredentials): Model<Api>[] {
  const creds = credentials as CopilotCredentials;
  const domain = creds.enterpriseUrl ? (normalizeDomain(creds.enterpriseUrl) ?? undefined) : undefined;
  const baseUrl = getGitHubCopilotBaseUrl(creds.access, domain);
  return models.map((m) => (m.provider === "github-copilot" ? { ...m, baseUrl } : m));
 },
};
```

## File: `packages/coding-agent/src/core/auth-storage.ts`

Source: <https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/src/core/auth-storage.ts>

```ts
/**
 * Credential storage for API keys and OAuth tokens.
 * Handles loading, saving, and refreshing credentials from auth.json.
 *
 * Uses file locking to prevent race conditions when multiple pi instances
 * try to refresh tokens simultaneously.
 */

import {
 getEnvApiKey,
 type OAuthCredentials,
 type OAuthLoginCallbacks,
 type OAuthProviderId,
} from "@mariozechner/pi-ai";
import { getOAuthApiKey, getOAuthProvider, getOAuthProviders } from "@mariozechner/pi-ai/oauth";
import { chmodSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "fs";
import { dirname, join } from "path";
import lockfile from "proper-lockfile";
import { getAgentDir } from "../config.js";
import { resolveConfigValue } from "./resolve-config-value.js";

export type ApiKeyCredential = {
 type: "api_key";
 key: string;
};

export type OAuthCredential = {
 type: "oauth";
} & OAuthCredentials;

export type AuthCredential = ApiKeyCredential | OAuthCredential;

export type AuthStorageData = Record<string, AuthCredential>;

type LockResult<T> = {
 result: T;
 next?: string;
};

export interface AuthStorageBackend {
 withLock<T>(fn: (current: string | undefined) => LockResult<T>): T;
 withLockAsync<T>(fn: (current: string | undefined) => Promise<LockResult<T>>): Promise<T>;
}

export class FileAuthStorageBackend implements AuthStorageBackend {
 constructor(private authPath: string = join(getAgentDir(), "auth.json")) {}

 private ensureParentDir(): void {
  const dir = dirname(this.authPath);
  if (!existsSync(dir)) {
   mkdirSync(dir, { recursive: true, mode: 0o700 });
  }
 }

 private ensureFileExists(): void {
  if (!existsSync(this.authPath)) {
   writeFileSync(this.authPath, "{}", "utf-8");
   chmodSync(this.authPath, 0o600);
  }
 }

 private acquireLockSyncWithRetry(path: string): () => void {
  const maxAttempts = 10;
  const delayMs = 20;
  let lastError: unknown;

  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
   try {
    return lockfile.lockSync(path, { realpath: false });
   } catch (error) {
    const code =
     typeof error === "object" && error !== null && "code" in error
      ? String((error as { code?: unknown }).code)
      : undefined;
    if (code !== "ELOCKED" || attempt === maxAttempts) {
     throw error;
    }
    lastError = error;
    const start = Date.now();
    while (Date.now() - start < delayMs) {
     // Sleep synchronously to avoid changing callers to async.
    }
   }
  }

  throw (lastError as Error) ?? new Error("Failed to acquire auth storage lock");
 }

 withLock<T>(fn: (current: string | undefined) => LockResult<T>): T {
  this.ensureParentDir();
  this.ensureFileExists();

  let release: (() => void) | undefined;
  try {
   release = this.acquireLockSyncWithRetry(this.authPath);
   const current = existsSync(this.authPath) ? readFileSync(this.authPath, "utf-8") : undefined;
   const { result, next } = fn(current);
   if (next !== undefined) {
    writeFileSync(this.authPath, next, "utf-8");
    chmodSync(this.authPath, 0o600);
   }
   return result;
  } finally {
   if (release) {
    release();
   }
  }
 }

 async withLockAsync<T>(fn: (current: string | undefined) => Promise<LockResult<T>>): Promise<T> {
  this.ensureParentDir();
  this.ensureFileExists();

  let release: (() => Promise<void>) | undefined;
  let lockCompromised = false;
  let lockCompromisedError: Error | undefined;
  const throwIfCompromised = () => {
   if (lockCompromised) {
    throw lockCompromisedError ?? new Error("Auth storage lock was compromised");
   }
  };

  try {
   release = await lockfile.lock(this.authPath, {
    retries: {
     retries: 10,
     factor: 2,
     minTimeout: 100,
     maxTimeout: 10000,
     randomize: true,
    },
    stale: 30000,
    onCompromised: (err) => {
     lockCompromised = true;
     lockCompromisedError = err;
    },
   });

   throwIfCompromised();
   const current = existsSync(this.authPath) ? readFileSync(this.authPath, "utf-8") : undefined;
   const { result, next } = await fn(current);
   throwIfCompromised();
   if (next !== undefined) {
    writeFileSync(this.authPath, next, "utf-8");
    chmodSync(this.authPath, 0o600);
   }
   throwIfCompromised();
   return result;
  } finally {
   if (release) {
    try {
     await release();
    } catch {
     // Ignore unlock errors when lock is compromised.
    }
   }
  }
 }
}

export class InMemoryAuthStorageBackend implements AuthStorageBackend {
 private value: string | undefined;

 withLock<T>(fn: (current: string | undefined) => LockResult<T>): T {
  const { result, next } = fn(this.value);
  if (next !== undefined) {
   this.value = next;
  }
  return result;
 }

 async withLockAsync<T>(fn: (current: string | undefined) => Promise<LockResult<T>>): Promise<T> {
  const { result, next } = await fn(this.value);
  if (next !== undefined) {
   this.value = next;
  }
  return result;
 }
}

/**
 * Credential storage backed by a JSON file.
 */
export class AuthStorage {
 private data: AuthStorageData = {};
 private runtimeOverrides: Map<string, string> = new Map();
 private fallbackResolver?: (provider: string) => string | undefined;
 private loadError: Error | null = null;
 private errors: Error[] = [];

 private constructor(private storage: AuthStorageBackend) {
  this.reload();
 }

 static create(authPath?: string): AuthStorage {
  return new AuthStorage(new FileAuthStorageBackend(authPath ?? join(getAgentDir(), "auth.json")));
 }

 static fromStorage(storage: AuthStorageBackend): AuthStorage {
  return new AuthStorage(storage);
 }

 static inMemory(data: AuthStorageData = {}): AuthStorage {
  const storage = new InMemoryAuthStorageBackend();
  storage.withLock(() => ({ result: undefined, next: JSON.stringify(data, null, 2) }));
  return AuthStorage.fromStorage(storage);
 }

 /**
  * Set a runtime API key override (not persisted to disk).
  * Used for CLI --api-key flag.
  */
 setRuntimeApiKey(provider: string, apiKey: string): void {
  this.runtimeOverrides.set(provider, apiKey);
 }

 /**
  * Remove a runtime API key override.
  */
 removeRuntimeApiKey(provider: string): void {
  this.runtimeOverrides.delete(provider);
 }

 /**
  * Set a fallback resolver for API keys not found in auth.json or env vars.
  * Used for custom provider keys from models.json.
  */
 setFallbackResolver(resolver: (provider: string) => string | undefined): void {
  this.fallbackResolver = resolver;
 }

 private recordError(error: unknown): void {
  const normalizedError = error instanceof Error ? error : new Error(String(error));
  this.errors.push(normalizedError);
 }

 private parseStorageData(content: string | undefined): AuthStorageData {
  if (!content) {
   return {};
  }
  return JSON.parse(content) as AuthStorageData;
 }

 /**
  * Reload credentials from storage.
  */
 reload(): void {
  let content: string | undefined;
  try {
   this.storage.withLock((current) => {
    content = current;
    return { result: undefined };
   });
   this.data = this.parseStorageData(content);
   this.loadError = null;
  } catch (error) {
   this.loadError = error as Error;
   this.recordError(error);
  }
 }

 private persistProviderChange(provider: string, credential: AuthCredential | undefined): void {
  if (this.loadError) {
   return;
  }

  try {
   this.storage.withLock((current) => {
    const currentData = this.parseStorageData(current);
    const merged: AuthStorageData = { ...currentData };
    if (credential) {
     merged[provider] = credential;
    } else {
     delete merged[provider];
    }
    return { result: undefined, next: JSON.stringify(merged, null, 2) };
   });
  } catch (error) {
   this.recordError(error);
  }
 }

 /**
  * Get credential for a provider.
  */
 get(provider: string): AuthCredential | undefined {
  return this.data[provider] ?? undefined;
 }

 /**
  * Set credential for a provider.
  */
 set(provider: string, credential: AuthCredential): void {
  this.data[provider] = credential;
  this.persistProviderChange(provider, credential);
 }

 /**
  * Remove credential for a provider.
  */
 remove(provider: string): void {
  delete this.data[provider];
  this.persistProviderChange(provider, undefined);
 }

 /**
  * List all providers with credentials.
  */
 list(): string[] {
  return Object.keys(this.data);
 }

 /**
  * Check if credentials exist for a provider in auth.json.
  */
 has(provider: string): boolean {
  return provider in this.data;
 }

 /**
  * Check if any form of auth is configured for a provider.
  * Unlike getApiKey(), this doesn't refresh OAuth tokens.
  */
 hasAuth(provider: string): boolean {
  if (this.runtimeOverrides.has(provider)) return true;
  if (this.data[provider]) return true;
  if (getEnvApiKey(provider)) return true;
  if (this.fallbackResolver?.(provider)) return true;
  return false;
 }

 /**
  * Get all credentials (for passing to getOAuthApiKey).
  */
 getAll(): AuthStorageData {
  return { ...this.data };
 }

 drainErrors(): Error[] {
  const drained = [...this.errors];
  this.errors = [];
  return drained;
 }

 /**
  * Login to an OAuth provider.
  */
 async login(providerId: OAuthProviderId, callbacks: OAuthLoginCallbacks): Promise<void> {
  const provider = getOAuthProvider(providerId);
  if (!provider) {
   throw new Error(`Unknown OAuth provider: ${providerId}`);
  }

  const credentials = await provider.login(callbacks);
  this.set(providerId, { type: "oauth", ...credentials });
 }

 /**
  * Logout from a provider.
  */
 logout(provider: string): void {
  this.remove(provider);
 }

 /**
  * Refresh OAuth token with backend locking to prevent race conditions.
  * Multiple pi instances may try to refresh simultaneously when tokens expire.
  */
 private async refreshOAuthTokenWithLock(
  providerId: OAuthProviderId,
 ): Promise<{ apiKey: string; newCredentials: OAuthCredentials } | null> {
  const provider = getOAuthProvider(providerId);
  if (!provider) {
   return null;
  }

  const result = await this.storage.withLockAsync(async (current) => {
   const currentData = this.parseStorageData(current);
   this.data = currentData;
   this.loadError = null;

   const cred = currentData[providerId];
   if (cred?.type !== "oauth") {
    return { result: null };
   }

   if (Date.now() < cred.expires) {
    return { result: { apiKey: provider.getApiKey(cred), newCredentials: cred } };
   }

   const oauthCreds: Record<string, OAuthCredentials> = {};
   for (const [key, value] of Object.entries(currentData)) {
    if (value.type === "oauth") {
     oauthCreds[key] = value;
    }
   }

   const refreshed = await getOAuthApiKey(providerId, oauthCreds);
   if (!refreshed) {
    return { result: null };
   }

   const merged: AuthStorageData = {
    ...currentData,
    [providerId]: { type: "oauth", ...refreshed.newCredentials },
   };
   this.data = merged;
   this.loadError = null;
   return { result: refreshed, next: JSON.stringify(merged, null, 2) };
  });

  return result;
 }

 /**
  * Get API key for a provider.
  * Priority:
  * 1. Runtime override (CLI --api-key)
  * 2. API key from auth.json
  * 3. OAuth token from auth.json (auto-refreshed with locking)
  * 4. Environment variable
  * 5. Fallback resolver (models.json custom providers)
  */
 async getApiKey(providerId: string, options?: { includeFallback?: boolean }): Promise<string | undefined> {
  // Runtime override takes highest priority
  const runtimeKey = this.runtimeOverrides.get(providerId);
  if (runtimeKey) {
   return runtimeKey;
  }

  const cred = this.data[providerId];

  if (cred?.type === "api_key") {
   return resolveConfigValue(cred.key);
  }

  if (cred?.type === "oauth") {
   const provider = getOAuthProvider(providerId);
   if (!provider) {
    // Unknown OAuth provider, can't get API key
    return undefined;
   }

   // Check if token needs refresh
   const needsRefresh = Date.now() >= cred.expires;

   if (needsRefresh) {
    // Use locked refresh to prevent race conditions
    try {
     const result = await this.refreshOAuthTokenWithLock(providerId);
     if (result) {
      return result.apiKey;
     }
    } catch (error) {
     this.recordError(error);
     // Refresh failed - re-read file to check if another instance succeeded
     this.reload();
     const updatedCred = this.data[providerId];

     if (updatedCred?.type === "oauth" && Date.now() < updatedCred.expires) {
      // Another instance refreshed successfully, use those credentials
      return provider.getApiKey(updatedCred);
     }

     // Refresh truly failed - return undefined so model discovery skips this provider
     // User can /login to re-authenticate (credentials preserved for retry)
     return undefined;
    }
   } else {
    // Token not expired, use current access token
    return provider.getApiKey(cred);
   }
  }

  // Fall back to environment variable
  const envKey = getEnvApiKey(providerId);
  if (envKey) return envKey;

  // Fall back to custom resolver (e.g., models.json custom providers)
  if (options?.includeFallback !== false) {
   return this.fallbackResolver?.(providerId) ?? undefined;
  }

  return undefined;
 }

 /**
  * Get all registered OAuth providers
  */
 getOAuthProviders() {
  return getOAuthProviders();
 }
}
```

## File: `packages/web-ui/src/utils/auth-token.ts`

Source: <https://github.com/badlogic/pi-mono/blob/main/packages/web-ui/src/utils/auth-token.ts>

```ts
import PromptDialog from "@mariozechner/mini-lit/dist/PromptDialog.js";
import { i18n } from "./i18n.js";

export async function getAuthToken(): Promise<string | undefined> {
 let authToken: string | undefined = localStorage.getItem(`auth-token`) || "";
 if (authToken) return authToken;

 while (true) {
  authToken = (
   await PromptDialog.ask(i18n("Enter Auth Token"), i18n("Please enter your auth token."), "", true)
  )?.trim();
  if (authToken) {
   localStorage.setItem(`auth-token`, authToken);
   break;
  }
 }
 return authToken?.trim() || undefined;
}

export async function clearAuthToken() {
 localStorage.removeItem(`auth-token`);
}
```

## File: `packages/agent/src/proxy.ts`

Source: <https://github.com/badlogic/pi-mono/blob/main/packages/agent/src/proxy.ts>

```ts
/**
 * Proxy stream function for apps that route LLM calls through a server.
 * The server manages auth and proxies requests to LLM providers.
 */

// Internal import for JSON parsing utility
import {
 type AssistantMessage,
 type AssistantMessageEvent,
 type Context,
 EventStream,
 type Model,
 parseStreamingJson,
 type SimpleStreamOptions,
 type StopReason,
 type ToolCall,
} from "@mariozechner/pi-ai";

// Create stream class matching ProxyMessageEventStream
class ProxyMessageEventStream extends EventStream<AssistantMessageEvent, AssistantMessage> {
 constructor() {
  super(
   (event) => event.type === "done" || event.type === "error",
   (event) => {
    if (event.type === "done") return event.message;
    if (event.type === "error") return event.error;
    throw new Error("Unexpected event type");
   },
  );
 }
}

/**
 * Proxy event types - server sends these with partial field stripped to reduce bandwidth.
 */
export type ProxyAssistantMessageEvent =
 | { type: "start" }
 | { type: "text_start"; contentIndex: number }
 | { type: "text_delta"; contentIndex: number; delta: string }
 | { type: "text_end"; contentIndex: number; contentSignature?: string }
 | { type: "thinking_start"; contentIndex: number }
 | { type: "thinking_delta"; contentIndex: number; delta: string }
 | { type: "thinking_end"; contentIndex: number; contentSignature?: string }
 | { type: "toolcall_start"; contentIndex: number; id: string; toolName: string }
 | { type: "toolcall_delta"; contentIndex: number; delta: string }
 | { type: "toolcall_end"; contentIndex: number }
 | {
   type: "done";
   reason: Extract<StopReason, "stop" | "length" | "toolUse">;
   usage: AssistantMessage["usage"];
   }
 | {
   type: "error";
   reason: Extract<StopReason, "aborted" | "error">;
   errorMessage?: string;
   usage: AssistantMessage["usage"];
   };

export interface ProxyStreamOptions extends SimpleStreamOptions {
 /** Auth token for the proxy server */
 authToken: string;
 /** Proxy server URL (e.g., "https://genai.example.com") */
 proxyUrl: string;
}

/**
 * Stream function that proxies through a server instead of calling LLM providers directly.
 * The server strips the partial field from delta events to reduce bandwidth.
 * We reconstruct the partial message client-side.
 *
 * Use this as the `streamFn` option when creating an Agent that needs to go through a proxy.
 *
 * @example
 * ```typescript
 * const agent = new Agent({
 *   streamFn: (model, context, options) =>
 *     streamProxy(model, context, {
 *       ...options,
 *       authToken: await getAuthToken(),
 *       proxyUrl: "https://genai.example.com",
 *     }),
 * });
 * ```
 */
export function streamProxy(model: Model<any>, context: Context, options: ProxyStreamOptions): ProxyMessageEventStream {
 const stream = new ProxyMessageEventStream();

 (async () => {
  // Initialize the partial message that we'll build up from events
  const partial: AssistantMessage = {
   role: "assistant",
   stopReason: "stop",
   content: [],
   api: model.api,
   provider: model.provider,
   model: model.id,
   usage: {
    input: 0,
    output: 0,
    cacheRead: 0,
    cacheWrite: 0,
    totalTokens: 0,
    cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, total: 0 },
   },
   timestamp: Date.now(),
  };

  let reader: ReadableStreamDefaultReader<Uint8Array> | undefined;

  const abortHandler = () => {
   if (reader) {
    reader.cancel("Request aborted by user").catch(() => {});
   }
  };

  if (options.signal) {
   options.signal.addEventListener("abort", abortHandler);
  }

  try {
   const response = await fetch(`${options.proxyUrl}/api/stream`, {
    method: "POST",
    headers: {
     Authorization: `Bearer ${options.authToken}`,
     "Content-Type": "application/json",
    },
    body: JSON.stringify({
     model,
     context,
     options: {
      temperature: options.temperature,
      maxTokens: options.maxTokens,
      reasoning: options.reasoning,
     },
    }),
    signal: options.signal,
   });

   if (!response.ok) {
    let errorMessage = `Proxy error: ${response.status} ${response.statusText}`;
    try {
     const errorData = (await response.json()) as { error?: string };
     if (errorData.error) {
      errorMessage = `Proxy error: ${errorData.error}`;
     }
    } catch {
     // Couldn't parse error response
    }
    throw new Error(errorMessage);
   }

   reader = response.body!.getReader();
   const decoder = new TextDecoder();
   let buffer = "";

   while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    if (options.signal?.aborted) {
     throw new Error("Request aborted by user");
    }

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() || "";

    for (const line of lines) {
     if (line.startsWith("data: ")) {
      const data = line.slice(6).trim();
      if (data) {
       const proxyEvent = JSON.parse(data) as ProxyAssistantMessageEvent;
       const event = processProxyEvent(proxyEvent, partial);
       if (event) {
        stream.push(event);
       }
      }
     }
    }
   }

   if (options.signal?.aborted) {
    throw new Error("Request aborted by user");
   }

   stream.end();
  } catch (error) {
   const errorMessage = error instanceof Error ? error.message : String(error);
   const reason = options.signal?.aborted ? "aborted" : "error";
   partial.stopReason = reason;
   partial.errorMessage = errorMessage;
   stream.push({
    type: "error",
    reason,
    error: partial,
   });
   stream.end();
  } finally {
   if (options.signal) {
    options.signal.removeEventListener("abort", abortHandler);
   }
  }
 })();

 return stream;
}

/**
 * Process a proxy event and update the partial message.
 */
function processProxyEvent(
 proxyEvent: ProxyAssistantMessageEvent,
 partial: AssistantMessage,
): AssistantMessageEvent | undefined {
 switch (proxyEvent.type) {
  case "start":
   return { type: "start", partial };

  case "text_start":
   partial.content[proxyEvent.contentIndex] = { type: "text", text: "" };
   return { type: "text_start", contentIndex: proxyEvent.contentIndex, partial };

  case "text_delta": {
   const content = partial.content[proxyEvent.contentIndex];
   if (content?.type === "text") {
    content.text += proxyEvent.delta;
    return {
     type: "text_delta",
     contentIndex: proxyEvent.contentIndex,
     delta: proxyEvent.delta,
     partial,
    };
   }
   throw new Error("Received text_delta for non-text content");
  }

  case "text_end": {
   const content = partial.content[proxyEvent.contentIndex];
   if (content?.type === "text") {
    content.textSignature = proxyEvent.contentSignature;
    return {
     type: "text_end",
     contentIndex: proxyEvent.contentIndex,
     content: content.text,
     partial,
    };
   }
   throw new Error("Received text_end for non-text content");
  }

  case "thinking_start":
   partial.content[proxyEvent.contentIndex] = { type: "thinking", thinking: "" };
   return { type: "thinking_start", contentIndex: proxyEvent.contentIndex, partial };

  case "thinking_delta": {
   const content = partial.content[proxyEvent.contentIndex];
   if (content?.type === "thinking") {
    content.thinking += proxyEvent.delta;
    return {
     type: "thinking_delta",
     contentIndex: proxyEvent.contentIndex,
     delta: proxyEvent.delta,
     partial,
    };
   }
   throw new Error("Received thinking_delta for non-thinking content");
  }

  case "thinking_end": {
   const content = partial.content[proxyEvent.contentIndex];
   if (content?.type === "thinking") {
    content.thinkingSignature = proxyEvent.contentSignature;
    return {
     type: "thinking_end",
     contentIndex: proxyEvent.contentIndex,
     content: content.thinking,
     partial,
    };
   }
   throw new Error("Received thinking_end for non-thinking content");
  }

  case "toolcall_start":
   partial.content[proxyEvent.contentIndex] = {
    type: "toolCall",
    id: proxyEvent.id,
    name: proxyEvent.toolName,
    arguments: {},
    partialJson: "",
   } satisfies ToolCall & { partialJson: string } as ToolCall;
   return { type: "toolcall_start", contentIndex: proxyEvent.contentIndex, partial };

  case "toolcall_delta": {
   const content = partial.content[proxyEvent.contentIndex];
   if (content?.type === "toolCall") {
    (content as any).partialJson += proxyEvent.delta;
    content.arguments = parseStreamingJson((content as any).partialJson) || {};
    partial.content[proxyEvent.contentIndex] = { ...content }; // Trigger reactivity
    return {
     type: "toolcall_delta",
     contentIndex: proxyEvent.contentIndex,
     delta: proxyEvent.delta,
     partial,
    };
   }
   throw new Error("Received toolcall_delta for non-toolCall content");
  }

  case "toolcall_end": {
   const content = partial.content[proxyEvent.contentIndex];
   if (content?.type === "toolCall") {
    delete (content as any).partialJson;
    return {
     type: "toolcall_end",
     contentIndex: proxyEvent.contentIndex,
     toolCall: content,
     partial,
    };
   }
   return undefined;
  }

  case "done":
   partial.stopReason = proxyEvent.reason;
   partial.usage = proxyEvent.usage;
   return { type: "done", reason: proxyEvent.reason, message: partial };

  case "error":
   partial.stopReason = proxyEvent.reason;
   partial.errorMessage = proxyEvent.errorMessage;
   partial.usage = proxyEvent.usage;
   return { type: "error", reason: proxyEvent.reason, error: partial };

  default: {
   const _exhaustiveCheck: never = proxyEvent;
   console.warn(`Unhandled proxy event type: ${(proxyEvent as any).type}`);
   return undefined;
  }
 }
}
```

## File: `packages/web-ui/src/utils/proxy-utils.ts`

Source: <https://github.com/badlogic/pi-mono/blob/main/packages/web-ui/src/utils/proxy-utils.ts>

```ts
import type { Api, Context, Model, SimpleStreamOptions } from "@mariozechner/pi-ai";
import { streamSimple } from "@mariozechner/pi-ai";

/**
 * Centralized proxy decision logic.
 *
 * Determines whether to use a CORS proxy for LLM API requests based on:
 * - Provider name
 * - API key pattern (for providers where it matters)
 */

/**
 * Check if a provider/API key combination requires a CORS proxy.
 *
 * @param provider - Provider name (e.g., "anthropic", "openai", "zai")
 * @param apiKey - API key for the provider
 * @returns true if proxy is required, false otherwise
 */
export function shouldUseProxyForProvider(provider: string, apiKey: string): boolean {
 switch (provider.toLowerCase()) {
  case "zai":
   // Z-AI always requires proxy
   return true;

  case "anthropic":
   // Anthropic OAuth tokens (sk-ant-oat-*) require proxy
   // Regular API keys (sk-ant-api-*) do NOT require proxy
   return apiKey.startsWith("sk-ant-oat") || apiKey.startsWith("{");

  case "openai-codex":
   // Codex uses chatgpt.com/backend-api which has no CORS
   return true;

  // These providers work without proxy
  case "openai":
  case "google":
  case "groq":
  case "openrouter":
  case "cerebras":
  case "xai":
  case "ollama":
  case "lmstudio":
  case "github-copilot":
   return false;

  // Unknown providers - assume no proxy needed
  // This allows new providers to work by default
  default:
   return false;
 }
}

/**
 * Apply CORS proxy to a model's baseUrl if needed.
 *
 * @param model - The model to potentially proxy
 * @param apiKey - API key for the provider
 * @param proxyUrl - CORS proxy URL (e.g., "https://proxy.mariozechner.at/proxy")
 * @returns Model with modified baseUrl if proxy is needed, otherwise original model
 */
export function applyProxyIfNeeded<T extends Api>(model: Model<T>, apiKey: string, proxyUrl?: string): Model<T> {
 // If no proxy URL configured, return original model
 if (!proxyUrl) {
  return model;
 }

 // If model has no baseUrl, can't proxy it
 if (!model.baseUrl) {
  return model;
 }

 // Check if this provider/key needs proxy
 if (!shouldUseProxyForProvider(model.provider, apiKey)) {
  return model;
 }

 // Apply proxy to baseUrl
 return {
  ...model,
  baseUrl: `${proxyUrl}/?url=${encodeURIComponent(model.baseUrl)}`,
 };
}

/**
 * Check if an error is likely a CORS error.
 *
 * CORS errors in browsers typically manifest as:
 * - TypeError with message "Failed to fetch"
 * - NetworkError
 *
 * @param error - The error to check
 * @returns true if error is likely a CORS error
 */
export function isCorsError(error: unknown): boolean {
 if (!(error instanceof Error)) {
  return false;
 }

 // Check for common CORS error patterns
 const message = error.message.toLowerCase();

 // "Failed to fetch" is the standard CORS error in most browsers
 if (error.name === "TypeError" && message.includes("failed to fetch")) {
  return true;
 }

 // Some browsers report "NetworkError"
 if (error.name === "NetworkError") {
  return true;
 }

 // CORS-specific messages
 if (message.includes("cors") || message.includes("cross-origin")) {
  return true;
 }

 return false;
}

/**
 * Create a streamFn that applies CORS proxy when needed.
 * Reads proxy settings from storage on each call.
 *
 * @param getProxyUrl - Async function to get current proxy URL (or undefined if disabled)
 * @returns A streamFn compatible with Agent's streamFn option
 */
export function createStreamFn(getProxyUrl: () => Promise<string | undefined>) {
 return async (model: Model<any>, context: Context, options?: SimpleStreamOptions) => {
  const apiKey = options?.apiKey;
  const proxyUrl = await getProxyUrl();

  if (!apiKey || !proxyUrl) {
   return streamSimple(model, context, options);
  }

  const proxiedModel = applyProxyIfNeeded(model, apiKey, proxyUrl);
  return streamSimple(proxiedModel, context, options);
 };
}
```

## File: `packages/web-ui/src/dialogs/SettingsDialog.ts`

Source: <https://github.com/badlogic/pi-mono/blob/main/packages/web-ui/src/dialogs/SettingsDialog.ts>

```ts
import { i18n } from "@mariozechner/mini-lit";
import { Dialog, DialogContent, DialogHeader } from "@mariozechner/mini-lit/dist/Dialog.js";
import { Input } from "@mariozechner/mini-lit/dist/Input.js";
import { Label } from "@mariozechner/mini-lit/dist/Label.js";
import { Switch } from "@mariozechner/mini-lit/dist/Switch.js";
import { getProviders } from "@mariozechner/pi-ai";
import { html, LitElement, type TemplateResult } from "lit";
import { customElement, property, state } from "lit/decorators.js";
import "../components/ProviderKeyInput.js";
import { getAppStorage } from "../storage/app-storage.js";

// Base class for settings tabs
export abstract class SettingsTab extends LitElement {
 abstract getTabName(): string;

 protected createRenderRoot() {
  return this;
 }
}

// API Keys Tab
@customElement("api-keys-tab")
export class ApiKeysTab extends SettingsTab {
 getTabName(): string {
  return i18n("API Keys");
 }

 render(): TemplateResult {
  const providers = getProviders();

  return html`
   <div class="flex flex-col gap-6">
    <p class="text-sm text-muted-foreground">
     ${i18n("Configure API keys for LLM providers. Keys are stored locally in your browser.")}
    </p>
    ${providers.map((provider) => html`<provider-key-input .provider=${provider}></provider-key-input>`)}
   </div>
  `;
 }
}

// Proxy Tab
@customElement("proxy-tab")
export class ProxyTab extends SettingsTab {
 @state() private proxyEnabled = false;
 @state() private proxyUrl = "http://localhost:3001";

 override async connectedCallback() {
  super.connectedCallback();
  // Load proxy settings when tab is connected
  try {
   const storage = getAppStorage();
   const enabled = await storage.settings.get<boolean>("proxy.enabled");
   const url = await storage.settings.get<string>("proxy.url");

   if (enabled !== null) this.proxyEnabled = enabled;
   if (url !== null) this.proxyUrl = url;
  } catch (error) {
   console.error("Failed to load proxy settings:", error);
  }
 }

 private async saveProxySettings() {
  try {
   const storage = getAppStorage();
   await storage.settings.set("proxy.enabled", this.proxyEnabled);
   await storage.settings.set("proxy.url", this.proxyUrl);
  } catch (error) {
   console.error("Failed to save proxy settings:", error);
  }
 }

 getTabName(): string {
  return i18n("Proxy");
 }

 render(): TemplateResult {
  return html`
   <div class="flex flex-col gap-4">
    <p class="text-sm text-muted-foreground">
     ${i18n("Allows browser-based apps to bypass CORS restrictions when calling LLM providers. Required for Z-AI and Anthropic with OAuth token.")}
    </p>

    <div class="flex items-center justify-between">
     <span class="text-sm font-medium text-foreground">${i18n("Use CORS Proxy")}</span>
     ${Switch({
      checked: this.proxyEnabled,
      onChange: (checked: boolean) => {
       this.proxyEnabled = checked;
       this.saveProxySettings();
      },
     })}
    </div>

    <div class="space-y-2">
     ${Label({ children: i18n("Proxy URL") })}
     ${Input({
      type: "text",
      value: this.proxyUrl,
      disabled: !this.proxyEnabled,
      onInput: (e) => {
       this.proxyUrl = (e.target as HTMLInputElement).value;
      },
      onChange: () => this.saveProxySettings(),
     })}
     <p class="text-xs text-muted-foreground">
      ${i18n("Format: The proxy must accept requests as <proxy-url>/?url=<target-url>")}
     </p>
    </div>
   </div>
  `;
 }
}

@customElement("settings-dialog")
export class SettingsDialog extends LitElement {
 @property({ type: Array, attribute: false }) tabs: SettingsTab[] = [];
 @state() private isOpen = false;
 @state() private activeTabIndex = 0;

 protected createRenderRoot() {
  return this;
 }

 private onCloseCallback?: () => void;

 static async open(tabs: SettingsTab[], onClose?: () => void) {
  const dialog = new SettingsDialog();
  dialog.tabs = tabs;
  dialog.onCloseCallback = onClose;
  dialog.isOpen = true;
  document.body.appendChild(dialog);
 }

 private setActiveTab(index: number) {
  this.activeTabIndex = index;
 }

 private renderSidebarItem(tab: SettingsTab, index: number): TemplateResult {
  const isActive = this.activeTabIndex === index;
  return html`
   <button
    class="w-full text-left px-4 py-3 rounded-md transition-colors ${
     isActive
      ? "bg-secondary text-foreground font-medium"
      : "text-muted-foreground hover:bg-secondary/50 hover:text-foreground"
    }"
    @click=${() => this.setActiveTab(index)}
   >
    ${tab.getTabName()}
   </button>
  `;
 }

 private renderMobileTab(tab: SettingsTab, index: number): TemplateResult {
  const isActive = this.activeTabIndex === index;
  return html`
   <button
    class="px-3 py-2 text-sm font-medium transition-colors ${
     isActive ? "border-b-2 border-primary text-foreground" : "text-muted-foreground hover:text-foreground"
    }"
    @click=${() => this.setActiveTab(index)}
   >
    ${tab.getTabName()}
   </button>
  `;
 }

 render() {
  if (this.tabs.length === 0) {
   return html``;
  }

  return Dialog({
   isOpen: this.isOpen,
   onClose: () => {
    this.isOpen = false;
    this.remove();
    this.onCloseCallback?.();
   },
   width: "min(1000px, 90vw)",
   height: "min(800px, 90vh)",
   backdropClassName: "bg-black/50 backdrop-blur-sm",
   children: html`
    ${DialogContent({
     className: "h-full p-6",
     children: html`
      <div class="flex flex-col h-full overflow-hidden">
       <!-- Header -->
       <div class="pb-4 flex-shrink-0">${DialogHeader({ title: i18n("Settings") })}</div>

       <!-- Mobile Tabs -->
       <div class="md:hidden flex flex-shrink-0 pb-4">
        ${this.tabs.map((tab, index) => this.renderMobileTab(tab, index))}
       </div>

       <!-- Layout -->
       <div class="flex flex-1 overflow-hidden">
        <!-- Sidebar (desktop only) -->
        <div class="hidden md:block w-64 flex-shrink-0 space-y-1">
         ${this.tabs.map((tab, index) => this.renderSidebarItem(tab, index))}
        </div>

        <!-- Content -->
        <div class="flex-1 overflow-y-auto md:pl-6">
         ${this.tabs.map(
          (tab, index) =>
           html`<div style="display: ${this.activeTabIndex === index ? "block" : "none"}">${tab}</div>`,
         )}
        </div>
       </div>
      </div>
     `,
    })}
   `,
  });
 }
}
```

## File: `packages/ai/test/github-copilot-oauth.test.ts`

Source: <https://github.com/badlogic/pi-mono/blob/main/packages/ai/test/github-copilot-oauth.test.ts>

```ts
import { afterEach, describe, expect, it, vi } from "vitest";
import { loginGitHubCopilot } from "../src/utils/oauth/github-copilot.js";

function jsonResponse(body: unknown, status: number = 200): Response {
 return new Response(JSON.stringify(body), {
  status,
  headers: {
   "Content-Type": "application/json",
  },
 });
}

function getUrl(input: unknown): string {
 if (typeof input === "string") {
  return input;
 }
 if (input instanceof URL) {
  return input.toString();
 }
 if (input instanceof Request) {
  return input.url;
 }
 throw new Error(`Unsupported fetch input: ${String(input)}`);
}

describe("GitHub Copilot OAuth device flow", () => {
 afterEach(() => {
  vi.unstubAllGlobals();
  vi.useRealTimers();
 });

 it("waits before the first poll and increases the safety margin after slow_down", async () => {
  vi.useFakeTimers();
  const startTime = new Date("2026-03-09T00:00:00Z");
  vi.setSystemTime(startTime);

  const accessTokenPollTimes: number[] = [];
  const accessTokenResponses = [
   jsonResponse({ error: "authorization_pending", error_description: "pending" }),
   jsonResponse({ error: "slow_down", error_description: "slow down", interval: 10 }),
   jsonResponse({ access_token: "ghu_refresh_token" }),
  ];

  const fetchMock = vi.fn(async (input: unknown, init?: RequestInit): Promise<Response> => {
   const url = getUrl(input);

   if (url.endsWith("/login/device/code")) {
    expect(init?.method).toBe("POST");
    expect(init?.headers).toMatchObject({
     Accept: "application/json",
     "Content-Type": "application/x-www-form-urlencoded",
    });
    expect(String(init?.body)).toContain("client_id=");
    expect(String(init?.body)).toContain("scope=read%3Auser");
    return jsonResponse({
     device_code: "device-code",
     user_code: "ABCD-EFGH",
     verification_uri: "https://github.com/login/device",
     interval: 5,
     expires_in: 900,
    });
   }

   if (url.endsWith("/login/oauth/access_token")) {
    accessTokenPollTimes.push(Date.now());
    expect(init?.method).toBe("POST");
    expect(init?.headers).toMatchObject({
     Accept: "application/json",
     "Content-Type": "application/x-www-form-urlencoded",
    });
    expect(String(init?.body)).toContain("client_id=");
    expect(String(init?.body)).toContain("device_code=device-code");
    expect(String(init?.body)).toContain("grant_type=urn%3Aietf%3Aparams%3Aoauth%3Agrant-type%3Adevice_code");
    const response = accessTokenResponses.shift();
    if (!response) {
     throw new Error("Unexpected extra access token poll");
    }
    return response;
   }

   if (url.includes("/copilot_internal/v2/token")) {
    return jsonResponse({
     token: "tid=test;exp=9999999999;proxy-ep=proxy.individual.githubcopilot.com;",
     expires_at: 9999999999,
    });
   }

   if (url.includes("/models/") && url.endsWith("/policy")) {
    return new Response("", { status: 200 });
   }

   throw new Error(`Unexpected fetch URL: ${url}`);
  });

  vi.stubGlobal("fetch", fetchMock);

  const loginPromise = loginGitHubCopilot({
   onAuth: () => {},
   onPrompt: async () => "",
   onProgress: () => {},
  });

  await vi.advanceTimersByTimeAsync(0);
  expect(accessTokenPollTimes).toHaveLength(0);

  await vi.advanceTimersByTimeAsync(5999);
  expect(accessTokenPollTimes).toHaveLength(0);

  await vi.advanceTimersByTimeAsync(1);
  expect(accessTokenPollTimes).toHaveLength(1);

  await vi.advanceTimersByTimeAsync(5999);
  expect(accessTokenPollTimes).toHaveLength(1);

  await vi.advanceTimersByTimeAsync(1);
  expect(accessTokenPollTimes).toHaveLength(2);

  await vi.advanceTimersByTimeAsync(13999);
  expect(accessTokenPollTimes).toHaveLength(2);

  await vi.advanceTimersByTimeAsync(1);
  await loginPromise;

  expect(accessTokenPollTimes).toEqual([
   startTime.getTime() + 6000,
   startTime.getTime() + 12000,
   startTime.getTime() + 26000,
  ]);
 });

 it("uses the remaining lifetime for a final poll before timing out after repeated slow_down responses", async () => {
  vi.useFakeTimers();
  const startTime = new Date("2026-03-09T00:00:00Z");
  vi.setSystemTime(startTime);

  const accessTokenPollTimes: number[] = [];
  const accessTokenResponses = [
   jsonResponse({ error: "slow_down", error_description: "slow down", interval: 10 }),
   jsonResponse({ error: "slow_down", error_description: "still too fast", interval: 15 }),
   jsonResponse({ error: "authorization_pending", error_description: "pending" }),
  ];

  const fetchMock = vi.fn(async (input: unknown): Promise<Response> => {
   const url = getUrl(input);

   if (url.endsWith("/login/device/code")) {
    return jsonResponse({
     device_code: "device-code",
     user_code: "ABCD-EFGH",
     verification_uri: "https://github.com/login/device",
     interval: 5,
     expires_in: 25,
    });
   }

   if (url.endsWith("/login/oauth/access_token")) {
    accessTokenPollTimes.push(Date.now());
    const response = accessTokenResponses.shift();
    if (!response) {
     throw new Error("Unexpected extra access token poll");
    }
    return response;
   }

   throw new Error(`Unexpected fetch URL: ${url}`);
  });

  vi.stubGlobal("fetch", fetchMock);

  const loginPromise = loginGitHubCopilot({
   onAuth: () => {},
   onPrompt: async () => "",
  });
  const rejection = expect(loginPromise).rejects.toThrow(
   /Device flow timed out after one or more slow_down responses/,
  );

  await vi.advanceTimersByTimeAsync(6000);
  expect(accessTokenPollTimes).toEqual([startTime.getTime() + 6000]);

  await vi.advanceTimersByTimeAsync(14000);
  expect(accessTokenPollTimes).toEqual([startTime.getTime() + 6000, startTime.getTime() + 20000]);

  await vi.advanceTimersByTimeAsync(4999);
  expect(accessTokenPollTimes).toEqual([startTime.getTime() + 6000, startTime.getTime() + 20000]);

  await vi.advanceTimersByTimeAsync(1);
  await rejection;

  expect(accessTokenPollTimes).toEqual([
   startTime.getTime() + 6000,
   startTime.getTime() + 20000,
   startTime.getTime() + 25000,
  ]);
 });
});
```
