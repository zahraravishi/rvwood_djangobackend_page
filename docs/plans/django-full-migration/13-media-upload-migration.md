# Media and upload migration

Status: PLANNED

## Current state

Laravel and Django persist ProductImage/ProjectImage metadata paths only. Neither API accepts binary files or invokes storage. The frontend storefront references checked-in static images; the Product design reference can select/preview blobs but cannot upload or persist them.

Metadata persistence is not upload support.

## Target flow

```text
Frontend file -> same-origin BFF -> Django upload API -> decoded validation
-> local/S3-compatible storage -> MediaAsset DB row -> asset ID/URL
-> Product/variant/project association -> public rendering
```

## Media asset record

Introduce a target-owned record containing storage backend/bucket/key, original filename, detected MIME, byte size, width/height, checksum, status, creator, and timestamps. Domain image records reference an asset while retaining alt text, order, primary flag, and optional variant association. Public URLs are resolved, not stored as permanent application truth.

## Upload contract

`POST /api/v1/admin/media/images` is authenticated multipart input and returns a MediaAsset representation in the normal envelope. Planning limits: JPEG/PNG/WebP, maximum 5 MB, maximum 8000 pixels per side, random UUID storage names, server-side decoded-image validation, no trust in extension/client MIME. Strip or explicitly handle metadata; reject decompression bombs and malformed images.

Local development uses a mounted media volume. Production uses private S3-compatible object storage with short-lived signed access or a controlled public/CDN policy. Credentials remain server-only.

## Lifecycle rules

- Upload creates an asset before association; abandoned assets are cleaned after a grace period.
- Product association uses asset IDs, not client paths.
- Ordering and primary/variant association remain transactional domain metadata operations.
- Replace by creating/validating new asset, repointing transactionally, then asynchronously deleting the old object only if unreferenced.
- Deletion is soft/status-driven first. If physical cleanup is approved as asynchronous, MIG-06 becomes the earliest point to select and introduce a background runtime; cleanup must be idempotent and auditable. Celery is not predetermined.
- Cross-tenant/user ownership is checked even for unassociated assets.

## Legacy media adoption

Inventory every existing path and whether the bytes exist in frontend assets, Laravel local storage, object storage, or nowhere. Create legacy/external MediaAsset rows with checksum where accessible, copy bytes non-destructively into target storage if approved, verify count/checksum/rendering, then repoint references. Missing bytes are reported, not fabricated. Preserve original paths through rollback/observation.

## Gates

Validate type/size/dimensions/security, S3/local parity, interrupted/duplicate upload, association authorization, primary/order invariants, signed/public URL behavior, orphan cleanup, delete retry, backup/restore of metadata and objects, and frontend preview/progress/error/E2E. Laravel storage is retired only when no referenced asset resolves through it.
