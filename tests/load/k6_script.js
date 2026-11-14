/**
 * k6_script.js — Load test for GCC Control Tower API
 *
 * Tests:
 *  - GET  /health                       (unauthenticated)
 *  - POST /auth/token                   (login)
 *  - GET  /metrics/                     (authenticated, Redis-cached)
 *  - GET  /close/overview               (authenticated)
 *  - POST /ai/chat                      (authenticated, AI endpoint)
 *
 * Run:
 *   k6 run tests/load/k6_script.js
 *
 * Run with custom target URL:
 *   k6 run --env BASE_URL=http://your-api-host:8000 tests/load/k6_script.js
 *
 * Run with higher load:
 *   k6 run --env VUS=100 --env DURATION=10m tests/load/k6_script.js
 */

import http from "k6/http";
import { check, group, sleep } from "k6";
import { Counter, Rate, Trend } from "k6/metrics";
import { SharedArray } from "k6/data";

// ---------------------------------------------------------------------------
// Configuration
// ---------------------------------------------------------------------------

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";
const VUS      = parseInt(__ENV.VUS || "50");
const DURATION = __ENV.DURATION || "5m";

// Demo credentials (all 4 roles)
const USERS = new SharedArray("users", function () {
  return [
    { email: "leader@gcc.example", password: "demo123",  role: "gcc_leader" },
    { email: "head@gcc.example",   password: "demo123",  role: "function_head" },
    { email: "hq@gcc.example",     password: "demo123",  role: "hq_stakeholder" },
    { email: "admin@gcc.example",  password: "admin123", role: "admin" },
  ];
});

// ---------------------------------------------------------------------------
// k6 options
// ---------------------------------------------------------------------------

export const options = {
  scenarios: {
    // Scenario 1: Ramp up → steady → ramp down
    normal_load: {
      executor: "ramping-vus",
      startVUs: 0,
      stages: [
        { duration: "30s", target: Math.floor(VUS * 0.3) },   // ramp-up
        { duration: "3m",  target: VUS },                      // steady state
        { duration: "30s", target: Math.floor(VUS * 0.5) },   // partial ramp-down
        { duration: "30s", target: 0 },                        // ramp-down
      ],
      gracefulRampDown: "10s",
    },

    // Scenario 2: Spike test (10 VUs always doing health checks)
    health_spike: {
      executor: "constant-vus",
      vus: 10,
      duration: DURATION,
    },
  },

  thresholds: {
    // 95th percentile response time < 500ms for most endpoints
    "http_req_duration{name:health}":     ["p(95)<200"],   // health: very fast
    "http_req_duration{name:auth}":       ["p(95)<500"],   // login: moderate
    "http_req_duration{name:metrics}":    ["p(95)<300"],   // cached: fast
    "http_req_duration{name:close}":      ["p(95)<400"],
    "http_req_duration{name:ai_chat}":    ["p(95)<8000"],  // AI can be slower

    // Error rate < 1% for all endpoints
    "http_req_failed":                    ["rate<0.01"],
    "login_success_rate":                 ["rate>0.99"],
    "metrics_success_rate":               ["rate>0.99"],

    // Throughput: at least 50 requests/s during steady state
    "http_reqs":                          ["rate>50"],
  },
};

// ---------------------------------------------------------------------------
// Custom metrics
// ---------------------------------------------------------------------------

const loginSuccessRate   = new Rate("login_success_rate");
const metricsSuccessRate = new Rate("metrics_success_rate");
const aiResponseTime     = new Trend("ai_response_time_ms");
const reconResponseTime  = new Trend("recon_response_time_ms");

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function randomUser() {
  return USERS[Math.floor(Math.random() * USERS.length)];
}

function loginAndGetToken(user) {
  const payload = new URLSearchParams({
    username: user.email,
    password: user.password,
    grant_type: "password",
  }).toString();

  const res = http.post(`${BASE_URL}/auth/token`, payload, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    tags: { name: "auth" },
  });

  const ok = check(res, {
    "login: status 200":       (r) => r.status === 200,
    "login: has access_token": (r) => r.json("access_token") !== undefined,
  });

  loginSuccessRate.add(ok);
  return ok ? res.json("access_token") : null;
}

function authHeaders(token) {
  return {
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
    },
  };
}

// ---------------------------------------------------------------------------
// Setup: pre-login a token (runs once per VU setup)
// ---------------------------------------------------------------------------

export function setup() {
  // Verify API is reachable before test starts
  const health = http.get(`${BASE_URL}/health`, { tags: { name: "health" } });
  check(health, { "setup: API reachable": (r) => r.status === 200 });
  return {};
}

// ---------------------------------------------------------------------------
// Default function (runs in normal_load scenario)
// ---------------------------------------------------------------------------

export default function () {
  const user = randomUser();

  // ---- 1. Health check ----
  group("Health", function () {
    const res = http.get(`${BASE_URL}/health`, { tags: { name: "health" } });
    check(res, {
      "health: 200":    (r) => r.status === 200,
      "health: status": (r) => r.json("status") === "healthy",
    });
  });

  sleep(0.2);

  // ---- 2. Login ----
  let token = null;
  group("Authentication", function () {
    token = loginAndGetToken(user);
  });

  if (!token) {
    // If login failed, don't attempt authenticated endpoints
    sleep(1);
    return;
  }

  sleep(0.3);

  // ---- 3. Metrics (Redis-cached) ----
  group("Metrics", function () {
    const res = http.get(`${BASE_URL}/metrics/`, authHeaders(token));
    const ok = check(res, {
      "metrics: 200":        (r) => r.status === 200,
      "metrics: is array":   (r) => Array.isArray(r.json()),
      "metrics: has items":  (r) => r.json().length > 0,
    });
    metricsSuccessRate.add(ok);
  });

  sleep(0.2);

  // ---- 4. Close overview ----
  group("Close Overview", function () {
    const res = http.get(`${BASE_URL}/close/overview`, authHeaders(token));
    check(res, {
      "close: 200":               (r) => r.status === 200,
      "close: has stages":        (r) => r.json("stages") !== undefined,
      "close: overall_pct >= 0":  (r) => r.json("overall_completion_pct") >= 0,
    });
  });

  sleep(0.3);

  // ---- 5. Reconciliation summary ----
  group("Recon Summary", function () {
    const start = Date.now();
    const res = http.get(`${BASE_URL}/recon/summary`, authHeaders(token));
    reconResponseTime.add(Date.now() - start);
    check(res, {
      "recon: 200":            (r) => r.status === 200,
      "recon: has open_count": (r) => r.json("open_count") !== undefined,
    });
  });

  sleep(0.5);

  // ---- 6. Pipeline summary ----
  group("Pipeline Summary", function () {
    const res = http.get(`${BASE_URL}/pipelines/summary`, authHeaders(token));
    check(res, {
      "pipelines: 200":               (r) => r.status === 200,
      "pipelines: has health_pct":    (r) => r.json("health_pct") !== undefined,
    });
  });

  sleep(0.5);

  // ---- 7. AI Chat (1 in 5 iterations — it's expensive) ----
  if (Math.random() < 0.2) {
    group("AI Chat", function () {
      const start = Date.now();
      const payload = JSON.stringify({
        message: "What is the current close progress for November 2026?",
        history: [],
      });
      const res = http.post(`${BASE_URL}/ai/chat`, payload, {
        ...authHeaders(token),
        tags: { name: "ai_chat" },
        timeout: "30s",
      });
      aiResponseTime.add(Date.now() - start);
      check(res, {
        "ai: 200":          (r) => r.status === 200,
        "ai: has answer":   (r) => r.json("answer") !== undefined,
        "ai: answer length":(r) => (r.json("answer") || "").length > 20,
      });
    });
  }

  // Realistic user think time between page interactions
  sleep(Math.random() * 2 + 0.5);
}

// ---------------------------------------------------------------------------
// Health spike scenario (runs continuously)
// ---------------------------------------------------------------------------

export function healthSpike() {
  const res = http.get(`${BASE_URL}/health`, { tags: { name: "health_spike" } });
  check(res, { "health_spike: 200": (r) => r.status === 200 });
  sleep(0.5);
}

// ---------------------------------------------------------------------------
// Teardown
// ---------------------------------------------------------------------------

export function teardown(data) {
  console.log("Load test complete. Check thresholds above for pass/fail.");
}
