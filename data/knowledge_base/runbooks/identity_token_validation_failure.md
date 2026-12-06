
# Runbook: Identity Service Token Validation Failure

## 1. Overview

This runbook addresses token-validation failures involving OpenStack identity services and authentication middleware.

Nova services use identity tokens to authenticate requests. If the identity endpoint is unavailable or returns an error, token validation may fail.

## 2. Common Symptoms

- HTTP 503 during token validation.
- Unable to validate token errors.
- Failed to fetch token data from identity server.
- HTML error responses from the identity endpoint.
- Authentication middleware errors.

## 3. Possible Causes

- Identity service temporarily unavailable.
- Reverse proxy or load-balancer failure.
- Network connectivity interruption.
- Identity endpoint misconfiguration.
- Service overload or upstream dependency failure.

These are possible causes and must be investigated before confirming the root cause.

## 4. Investigation Procedure

### Step 1: Check identity service health

Verify that the identity service is running and responding to health checks.

### Step 2: Inspect identity logs

Review identity-service logs around the token-validation failure timestamp.

### Step 3: Verify endpoint connectivity

Check connectivity between Nova services and the configured identity endpoint.

### Step 4: Inspect reverse proxy

Review proxy and load-balancer logs for upstream failures and HTTP 503 responses.

### Step 5: Verify authentication configuration

Check identity endpoint configuration and middleware settings.

## 5. Recommended Resolution

- Restore identity service availability.
- Resolve upstream proxy or load-balancer failures.
- Correct network connectivity issues.
- Verify endpoint configuration.
- Retry token validation after service recovery.

## 6. Safety Precautions

- Do not disable token validation as a workaround.
- Do not expose authentication tokens or credentials in logs.
- Preserve relevant logs for investigation.
- Follow approved service-recovery procedures.

## 7. Verification

- Identity service health checks succeed.
- Token-validation requests receive successful responses.
- Nova authentication middleware operates normally.
- HTTP 503 errors no longer recur.

## 8. Dataset Evidence

Observed evidence includes HTTP 503 during token validation, an HTML identity response, and failure to fetch token data from the identity server.

The logs establish a token-validation failure but do not independently identify the underlying identity-service or infrastructure fault.
