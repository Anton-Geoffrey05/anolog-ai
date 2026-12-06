
# Runbook: Nova Image Cache and Disk Inspection Failure

## 1. Overview

This runbook addresses failures in the OpenStack Nova image-cache management process.

Nova periodically verifies cached disk images and their backing files. During this process, the image-cache manager may fail when a referenced instance disk is missing or cannot be inspected.

## 2. Common Symptoms

- InvalidDiskInfo exceptions.
- qemu-img inspection failures.
- Missing instance disk files.
- Unknown base file warnings.
- Failures in ComputeManager._run_image_cache_manager_pass.
- Errors during image-cache verification.

## 3. Possible Causes

- Instance cleanup overlapping with image-cache verification.
- Instance disk file deleted or missing.
- Storage filesystem or mount problems.
- Invalid or outdated backing-image references.
- Incomplete instance deletion or cleanup.

These are possible causes and must be investigated before confirming the root cause.

## 4. Investigation Procedure

### Step 1: Inspect the instance directory

Check whether the affected instance directory exists.

### Step 2: Verify the disk file

Check whether the expected disk file exists and is accessible.

### Step 3: Inspect Nova logs

Review compute manager, libvirt driver, and image-cache logs around the failure timestamp.

### Step 4: Review instance lifecycle

Check whether instance deletion, cleanup, or migration operations overlapped with the failure.

### Step 5: Inspect storage

Verify filesystem availability, mount status, permissions, and storage-related errors.

### Step 6: Review image-cache metadata

Inspect cached base images and their backing-file references.

## 5. Recommended Resolution

- Restore or regenerate missing instance disks only after validating the instance state and recovery procedure.
- Correct invalid backing-image references.
- Resolve storage availability or filesystem problems.
- Reconcile stale image-cache entries using supported Nova procedures.
- Re-run image-cache verification after the underlying issue is resolved.

## 6. Safety Precautions

- Never delete base images without checking active instance dependencies.
- Do not manually modify VM disk files while instances are active.
- Preserve logs before cleanup or recovery.
- Obtain operator approval before destructive actions.

## 7. Verification

- Confirm the instance disk is accessible.
- Confirm qemu-img inspection succeeds.
- Confirm image-cache verification completes.
- Check that the same error does not recur.

## 8. Dataset Evidence

Observed evidence includes InvalidDiskInfo, qemu-img execution failure, missing disk path, and Unknown base file warnings in Nova image-cache operations.

The observed missing-file error establishes that the disk path was unavailable at inspection time. It does not independently establish why the file was missing.
