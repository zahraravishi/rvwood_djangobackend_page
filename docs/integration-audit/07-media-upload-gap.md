# Media and upload gap

## Frontend behavior

- Storefront images are committed files under `public/images`.
- Product display supports one image string, not galleries or variant images.
- Product Create mock accepts one selected/dropped file and creates a blob URL preview.
- Its stated 5 MB limit is not enforced.
- No persistent ordering, primary selection, alt text, variant association, upload progress, retry, or durable URL exists.

## Backend behavior

- `ProductImage` stores path, alt text, sort order, primary flag, and optional variant.
- Nested Product JSON can persist this metadata.
- Validation covers path uniqueness, ownership, limits, and one-primary behavior.
- There is no FileField/ImageField, multipart parser, upload endpoint, signed upload, storage configuration, validation/processing, URL resolver, or deletion lifecycle.

## Metadata versus storage

```text
Implemented: durable path → Product JSON metadata → product_images row
Not implemented: browser file → upload → storage → durable path/URL → metadata
```

A browser blob URL cannot be persisted as a durable product image.

## Contract gaps

- Frontend expects a renderable URL; backend returns an opaque path.
- MIME, size, dimensions, naming, and error contracts are undefined.
- UI does not reliably produce primary/order metadata.
- Variant association exists only in Django.
- Replacement, deletion, and orphan cleanup are undefined.
- Remote image host configuration is absent.

## Readiness

**Media readiness: NOT READY for upload.** Metadata persistence is **PARTIALLY READY** once a durable path exists.
