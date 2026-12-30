---
name: backend-patterns
description: "Use for designing or reviewing REST API contracts (resources, status codes, pagination, versioning) and for Node.js server architecture, database optimization, caching and backend implementation patterns."
license: MIT
---

# Backend Development Patterns

Use this for the internals of a Node.js, Express, or Next.js backend: how a
request reaches the business logic, reads or updates data, and finishes reliably.
Inspect existing handlers, schema, tests, and deployment constraints first.
Use the simplest pattern that solves the observed problem. For the external REST
contract (URLs, response shape, and status codes) in any language, read
[API contract design](references/api-design.md).

## Pick the pattern for the problem

- **Request handling:** Keep the transport boundary small: validate inputs,
  invoke the application logic, and return a consistent response. Use middleware
  for shared concerns. Add a service or repository layer when it separates real
  business or persistence complexity, not just to wrap a one-line call.
- **Database access:** Select the fields you need and bound list queries. Check
  the query plan before adding an index. Batch related reads to avoid N+1
  queries. Use a transaction when several writes must succeed or fail together.
- **Caching:** Measure the bottleneck first. Cache repeated, safe-to-share reads
  only when you know the freshness needs, key scope, expiry, and invalidation
  rule. Keep tenant or user boundaries in cache keys where applicable.
- **Errors and retries:** Handle errors consistently at the boundary and keep
  internal details out of responses. Retry only transient failures and only
  when the operation is safe to repeat; bound attempts and backoff.
- **Access and limits:** Authenticate at the boundary and authorize the action
  and resource. Validate token signatures and expected claims. Apply limits at
  the right identity or tenant scope; an in-memory limiter is per process.
- **Jobs and logs:** Put work that cannot reliably finish within the request
  in a background job with an explicit retry and failure policy. Design for
  repeat delivery. Use structured logs and request or job IDs; omit secrets
  and sensitive payloads.

## Read only the reference that applies

- [Server structure](references/server-structure.md): REST routes, repositories,
  services, and middleware for a backend boundary.
- [Data and caching](references/data-and-caching.md): query tuning, N+1 fixes,
  transactions, Redis, and cache-aside.
- [Errors and retries](references/errors-and-retries.md): centralized error
  handling and bounded backoff.
- [Access and rate limiting](references/access-and-rate-limiting.md): JWT
  validation, role checks, and a single-process limiter.
- [Jobs and observability](references/jobs-and-observability.md): a basic queue
  and structured logging.

Treat the examples as starting points, not production guarantees. Use the
project's own libraries and security conventions. Verify the affected behavior
with focused tests or measurements, including the relevant failure path.
