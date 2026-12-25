---
name: api-design
description: REST API design patterns including resource naming, status codes, pagination, filtering, error responses, versioning, and rate limiting for production APIs. Use when designing or reviewing REST endpoints, resource names, status codes, pagination, or versioning.
license: MIT
---

# API Design Patterns

Use this skill to design or review a REST API contract: resource names, methods,
status codes, request and response shapes, pagination, access, and versioning.
Inspect the existing routes, client expectations, and API documentation first.
Follow the project's conventions unless the task explicitly changes them.

## Design the contract

1. **Identify the resource and action.** Use plural, lowercase, kebab-case
   resource names. Use nesting for a meaningful relationship and reserve verbs
   for actions that do not fit ordinary create, read, update, or delete behavior.
2. **Match the HTTP method to the operation.** Use GET for reads, POST for
   creation or actions, PUT for full replacement, PATCH for partial updates,
   and DELETE for removal. Decide which operations need to be safe to retry.
3. **Return a meaningful status.** Common choices: 200 for a successful response,
   201 and Location for creation, 204 for success without a body, 400 or 422 for
   invalid input, 401 for missing or invalid credentials, 403 for insufficient
   permission, 404 for a missing resource, 409 for a conflict, and 429 for
   throttling. Reserve 5xx responses for server faults.
4. **Keep responses consistent.** Follow the existing response and error format.
   Validate input at the boundary; return stable error codes and helpful
   field-level details without exposing stack traces, SQL, or secrets.
5. **Bound list endpoints.** Set a default and maximum page size and a
   deterministic sort. Use offset pagination for simple lists and cursor
   pagination when large or changing data makes offsets a poor fit. Define
   filter, sort, or search parameters only where clients need them.
6. **Define access and limits.** Identify public endpoints explicitly. For other
   endpoints, check authentication and resource-level authorization, including
   ownership or tenant boundaries. Follow the project's rate-limit strategy
   and include retry guidance when requests are throttled.
7. **Protect compatibility.** Prefer additive changes. For breaking changes,
   follow the project's versioning policy and give clients a documented
   migration and deprecation path.

## Load a reference only when needed

- [REST contract reference](references/rest-contracts.md): read the relevant
  section for detailed URL, status, response, pagination, filter, access,
  throttling, or versioning examples.
- [Framework implementation examples](references/implementation-examples.md):
  read only the applicable example if implementation help is needed for a
  Next.js API route, Django REST Framework view, or Go HTTP handler. Adapt it
  to the project's existing conventions rather than copying it wholesale.

## Before shipping

- [ ] Routes and HTTP methods communicate the resource and operation clearly.
- [ ] Success, validation, permission, not-found, and conflict cases use the
  intended status and documented response shape.
- [ ] Inputs are validated, errors do not leak internals, and permissions are
  checked at the resource boundary.
- [ ] List endpoints are bounded; ordering and pagination are documented.
- [ ] Rate limits and compatibility risks are handled where relevant.
- [ ] Update the API contract or OpenAPI documentation and test the affected
  success, validation, and authorization behavior.
