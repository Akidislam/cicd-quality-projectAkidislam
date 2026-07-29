// k6 load test script (Part 2)
// Run locally with:  k6 run loadtest.js
// Simulates 100 virtual users hitting the /calculate and /health endpoints.

import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  stages: [
    { duration: "30s", target: 50 },   // ramp up to 50 VUs
    { duration: "1m", target: 100 },   // ramp up to 100 VUs
    { duration: "1m", target: 100 },   // stay at 100 VUs
    { duration: "30s", target: 0 },    // ramp down
  ],
  thresholds: {
    http_req_duration: ["p(95)<500"],   // 95% of requests must finish under 500ms
    http_req_failed: ["rate<0.01"],     // failure rate must stay below 1%
  },
};

const BASE_URL = __ENV.BASE_URL || "http://localhost:5000";

export default function () {
  // Health check
  const healthRes = http.get(`${BASE_URL}/health`);
  check(healthRes, { "health status is 200": (r) => r.status === 200 });

  // Calculate endpoint
  const payload = JSON.stringify({ operation: "add", a: 10, b: 20 });
  const params = { headers: { "Content-Type": "application/json" } };
  const calcRes = http.post(`${BASE_URL}/calculate`, payload, params);
  check(calcRes, {
    "calculate status is 200": (r) => r.status === 200,
    "result is correct": (r) => JSON.parse(r.body).result === 30,
  });

  sleep(1);
}
