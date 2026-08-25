# Product Create/Edit deep gap audit

## Readiness verdict

**NOT READY** as a frontend/backend vertical slice.

STEP 02A is implemented on the backend, but there is no Product Create/Edit page in the Next.js application. The only field source available for comparison is the standalone create-product design reference, which explicitly has no API. There is no Product Edit UI at all.

## Required create contract absent from the UI

The Django create serializer requires top-level `name`, `slug`, `pricing_mode`, `fulfillment_type`, `custom_order_enabled`, `customizable_dimensions`, `is_active`, `is_featured`, `status`, and `variants`. The mock explicitly collects or visually expresses only name, custom-order enabled, some dimension customization, status, and one implicit set of variant-like fields.

The backend also requires at least one variant with new-variant `sku`, `is_default`, and `is_active`; price is required except in quote mode and exactly one active default is mandatory. The UI does not model a variant list, default variant, active variant, pricing mode, or fulfillment enum.

## Field comparison: mock UI → Django STEP 02A

| Frontend field | Backend field | Type | Required | Match | Notes |
|---|---|---|---:|---|---|
| Product name | `name` | string ≤200 | Yes | MATCH | No actual submission exists |
| Category label | `category_ids[]` | numeric IDs, max 20 | No | MISMATCH | Single label versus multiple IDs; no category API |
| Product code / SKU | `variants[].sku` | string ≤80 | New variant | PARTIAL MATCH | UI presents SKU as product-level |
| Brand | — | — | — | FRONTEND ONLY | No backend field |
| Short description | `short_description` | nullable string | No | MATCH | — |
| Full description | `description` | nullable string | No | PARTIAL MATCH | Rich-text format/sanitization unspecified |
| File selection | — | binary | — | FRONTEND ONLY | Backend JSON-only; no upload |
| Gallery path | `images[].path` | string | New image | PARTIAL MATCH | Mock has no durable path |
| Primary image | `images[].is_primary` | boolean | New image | PARTIAL MATCH | No persisted selector |
| Gallery order | `images[].sort_order` | integer | No | PARTIAL MATCH | No reorder behavior |
| Alt text | `images[].alt_text` | nullable string | No | BACKEND ONLY | No UI |
| Variant image | variant ID/SKU | ID/string | No | BACKEND ONLY | No variant UI |
| Depth/width/height | variant dimension fields | decimal | No | PARTIAL MATCH | Unit required when supplied |
| Thickness | `variants[].thickness` | decimal | No | BACKEND ONLY | No UI |
| Measurement unit | `measurement_unit` | enum | Conditional | PARTIAL MATCH | UI label only |
| Material/color/finish | variant fields | strings | No | PARTIAL MATCH | UI product-level; backend per variant |
| Weight | — | — | — | FRONTEND ONLY | No backend field |
| Main/original price | `compare_at_price` likely | integer Toman | Conditional | MISMATCH | Compare-at must exceed current price |
| Discounted price | `price` likely | integer Toman | Conditional | MISMATCH | Requires inverse mapping |
| Discount percentage | — | — | — | FRONTEND ONLY | Derivable only |
| Tax | — | — | — | FRONTEND ONLY | No backend field |
| Shipping cost | — | — | — | FRONTEND ONLY | No backend field |
| Stock | `variants[].inventory.quantity` | integer | No | PARTIAL MATCH | Backend per variant |
| Minimum stock | `low_stock_threshold` | integer | No | PARTIAL MATCH | Backend per variant |
| Stock status | derived | display | — | FRONTEND ONLY | Not a write field |
| Orderable toggle | ambiguous | boolean | — | MISMATCH | Meaning undefined |
| Draft/published | `status` | enum | Yes | PARTIAL MATCH | Label mapping possible |
| Publish date/time | `published_at` | ISO datetime | No | MISMATCH | Persian split values versus ISO/timezone |
| Custom order | `custom_order_enabled` | boolean | Yes | MATCH | Visual only |
| Lead time | `production_lead_time_days` | integer | Conditional | PARTIAL MATCH | Convert label to days |
| Per-dimension customization | `customizable_dimensions` | boolean | Yes | MISMATCH | Backend has one boolean |

## Backend-only fields/capabilities not collected

- Required `slug`, `pricing_mode`, `fulfillment_type`, `is_active`, and `is_featured`.
- Conditional `pricing_unit`.
- Product technical specifications, care/installation notes, sort and SEO.
- Variant rows, name, attributes, thickness, default/active flags, and sort order.
- Inventory tracking and backorder; reserved quantity is read-only.
- Image alt text, ordering controls, durable path, and variant association.

## Validation mismatches

- Localized digits/separators/percent symbols need JSON normalization.
- Compare-at price must be greater than price.
- Dimensions must be positive and require a unit.
- Made-to-order requires lead time; customizable dimensions require custom ordering.
- Categories must be distinct valid numeric IDs.
- Slug, SKU, and image path must be unique.
- UI has no mapper for backend field paths such as `variants.0.inventory.quantity`.

## Edit-specific gaps

There is no edit route or form. A correct edit integration needs GET hydration, nested IDs, omission/null/clear behavior, 404/409/422/500 states, unsaved changes, and a clear representation of non-deletion semantics.

## UI behavior that cannot persist today

Every mock interaction. Save Draft and Publish only display toasts; images exist only as blob URLs; toggles/radios/checks are visual; no payload is constructed.
