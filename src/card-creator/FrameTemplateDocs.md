# Frame Template Documentation

This document details the Frame Template system used in the MTG Card Creator. It explains the structure of frame template packages, the configuration schema, and the codebase implementation handling these templates.

## 1. Overview

The Frame Template system allows users to upload custom card designs as `.zip` packages. These packages contain a configuration file (`frame.json`) and a set of image assets. The application parses these packages to automatically generate and position layers (Frame/Image layers and Text layers) on the card canvas, and binds them to card data via a declarative logic engine.

## 2. Template Package Structure

A valid frame template is a ZIP file containing:

*   **`frame.json`**: The core configuration file defining regions, text fields, and color variants.
*   **`assets/`**: A directory containing all image assets (PNG, JPG, WEBP) referenced in `frame.json`.

**Example Structure:**
```text
my-template.zip
├── frame.json
└── assets/
    ├── border_white.png
    ├── border_blue.png
    ├── textbox_white.png
    └── mask.png
```

## 3. Configuration Schema (`frame.json`)

The `frame.json` file is strict JSON. The TypeScript interfaces for this schema are defined in `src/types/frameTemplate.ts`.

### Root Object (`FrameTemplateConfig`)

| Property | Type | Description |
| :--- | :--- | :--- |
| `name` | string | **Required.** Name of the template. |
| `version` | string | **Required.** Version string (e.g., "1.0"). |
| `author` | string | Optional author name. |
| `colorVariants` | object | **Required.** Map of variant IDs to `ColorVariant` objects. |
| `regions` | object | **Required.** Map of region IDs to `RegionConfig` objects. |
| `textFields` | object | Map of field IDs to `TextFieldConfig` objects. |
| `imageSlots` | object | Map of slot IDs to `ImageSlotConfig` objects (for user-uploaded art). |
| `settings` | object | Global template settings (`FrameSettings`). |

### Color Variants (`ColorVariant`)

Defines data specific to a card color variant (e.g., White, Blue, Gold). The variant selection can be fully automatic via `findBestColorVariant` based on card colors.

| Property | Type | Description |
| :--- | :--- | :--- |
| `displayName` | string | **Required.** Human-readable name (e.g., "Golgari"). |
| `colors` | string[] | Optional. List of color codes (e.g., `["B", "G"]`) for automatic color matching. |
| `assets` | object | **Required.** Map of regionId to asset filename OR `AssetOverride` object. |
| `textFields` | object | Optional. Overrides for `TextFieldConfig` specific to this variant. Allows adding new text fields or modifying existing ones. |

**Example (Asset Override):**
```json
"assets": {
  "border": "border_white.png",
  "textbox": {
    "path": "textbox_white.png",
    "opacity": 0.8,
    "styles": {
       "colorOverlay": { "enabled": true, "color": "#ffffff", "blendMode": "soft-light", "opacity": 0.5 }
    }
  }
}
```

### Regions (`RegionConfig`)

Defines where frame elements correspond to physical locations on the card.

| Property | Type | Description |
| :--- | :--- | :--- |
| `x`, `y` | number | Position in mm from top-left (including bleed). |
| `width`, `height` | number | Dimensions in mm. |
| `zIndex` | number | Layer stacking order (higher is strictly on top). |
| `opacity` | number | Default opacity (0-1). |
| `blendMode` | string | CSS mix-blend-mode (e.g., "multiply", "screen"). |
| `description` | string | Intent/label for this region. |
| `brightness` | number | Value from 0-2 (default 1.0). |
| `contrast` | number | Value from -100 to 100 (default 0). |
| `logic` | LogicRule[] | Optional. Determines automatic visibility and text population binding. |
| `styles` | LayerStyles | Advanced visual effects (Overlays, etc.). |

### Image Slots (`ImageSlotConfig`)

Defines placeholders where user-uploaded art (or Scryfall art) is placed. Supports most properties of `RegionConfig` including masking, zIndex, filters, logic, and styles. These are rendered behind or between frame elements depending on `zIndex`.

### Text Fields (`TextFieldConfig`)

Defines default placement, styling, and flow for text layers. Text layers are dynamically mapped from PSD fields or hand-authored.

| Property | Type | Description |
| :--- | :--- | :--- |
| `x`, `y`, `width`, `height` | number | Bounding box in mm. |
| `role` | string | Optional. Maps the text area to semantic roles ("name", "cost", "type", "rules", "flavor", "author", "pt", "loyalty"). |
| `font` | string | Font family name (e.g., "PlantinMTProRg", "Beleren"). |
| `fontSize` | number | Font size in points. |
| `fontColor` | string | Hex color code. |
| `alignment` | "left" \| "center" \| "right" \| "justified" | Horizontal alignment. |
| `verticalAlign` | "top" \| "middle" \| "bottom" | Vertical alignment. |
| `shrinkToFit` | boolean | If true, text scales down to fit the box. |
| `singleLineAutoFit` | boolean | If true, fits text on a single line without wrapping. |
| `verticalCenterIfSingleLine`| boolean | If true, vertically centers text if it only takes one line. |
| `uppercase` | boolean | If true, forces all text content to uppercase. |
| `paragraphSpacing` | number | Multiplier for paragraph spacing (defaults to auto/dynamic if undefined). |
| `lineHeight` | number | Line spacing multiplier (default 1.2). |
| `strokeColor`, `strokeWidth` | string, number | Optional text outline. |
| `letterSpacing` | number | Spacing between characters in pixels. |
| `parseSymbols` | boolean | If true, parses `{T}`, `{W}` etc. as mana symbols. |
| `symbolFontSize` | number | Override size for mana symbols specifically. |
| `symbolVerticalOffset` | number | Override vertical offset for symbols. |
| `defaultText` | string | Default text content if set. |
| `layoutLink` | object | Relational layout. E.g. `{"mode": "below", "anchorFieldId": "oracle", "gap": 1}`. |
| `exclusionZones` | object[] | Array of rects (`x, y, width, height`) + logic rules that text must flow around. |
| `logic` | LogicRule[] | Optional. Data binding and conditional visibility logic. |
| `styles` | LayerStyles | Advanced visual effects. |

### Advanced Visuals (Masking & Styles)

Regions, Text Fields, and Image Slots support advanced rendering styles:

| Property | Type | Description |
| :--- | :--- | :--- |
| `alphaMask` | string | Path to PNG alpha mask (e.g., "assets/mask.png") or preset path (e.g., "presets/hg-mask-1.png"). |
| `alphaMaskTransform` | object | Transform for the alpha mask (`x`, `y`, `width`, `height`, `rotation`, `lockAspectRatio`). |
| `clip` | object | Hard rectangular clip relative to layer (`x`, `y`, `width`, `height`). |
| `mask` | object | Gradient mask definition. Has `type` ("linear" \| "radial"), `start`, `end`, and `stops`. |
| `styles.colorOverlay` | object | Fills the layer with a solid color (`enabled`, `color`, `opacity`, `blendMode`). |
| `styles.gradientOverlay`| object | Fills the layer with a linear/radial gradient (`enabled`, `type`, `angle`, `scale`, `colors`, `opacity`, `blendMode`). |

### Declarative Logic Engine (`LogicRule`)

Layers and Exclusion Zones can be automatically shown, hidden, or populated based on card data (e.g., from Scryfall) using the declarative logic engine. 

Each object in the `logic` array is a rule. All visibility rules must evaluate to true for the layer to be visible.

| Property | Type | Description |
| :--- | :--- | :--- |
| `action` | "show" \| "populate_text" | "show" dictates visibility. "populate_text" binds card data to the text content. |
| `apiField` | string \| string[] | The data field to check or populate (e.g., "type_line", "oracle_text", `["power", "toughness"]`). |
| `condition` | string | "exists", "includes", "includes_any", or "hasContent" (checks other layer text). |
| `value` | string \| string[] | The value to compare against for "includes" or "includes_any". |
| `format` | string | For `populate_text` with multiple fields (e.g. `"{power}/{toughness}"`). |
| `invert` | boolean | If true, reverses the boolean result of the condition. |

**Example (Populate PT Box Text and Show if Creature/Vehicle):**
```json
"logic": [
  {
    "action": "populate_text",
    "apiField": ["power", "toughness"],
    "format": "{power}/{toughness}"
  },
  {
    "apiField": "type_line",
    "condition": "includes_any",
    "value": ["Creature", "Vehicle"],
    "action": "show"
  }
]
```

### Global Frame Settings (`FrameSettings`)

| Property | Type | Description |
| :--- | :--- | :--- |
| `defaultColor` | string | The variant ID to apply by default (e.g., "blue"). |
| `supportsHybrid` | boolean | If true, enables hybrid (split) frame logic. |
| `supportsFullArt` | boolean | If true, enables full-art layout options. |
| `artBoxClip` | string | ID of a region to use as the clipping mask for art. |
| `ptBox` | object | Default rect for Power/Toughness (`x, y, w, h`). |
| `loyaltyBox` | object | Default rect for Loyalty (`x, y, w, h`). |
| `setSymbolRegion` | object | Bounding box for set symbols (`x, y, maxWidth, maxHeight`). |

## 4. Codebase Implementation

The implementation is split across types, utility logic, and UI components.

### 4.1. Type Definitions
**File:** `src/types/frameTemplate.ts`
Contains all TypeScript interfaces matching the JSON schema (`FrameTemplateConfig`, `RegionConfig`, etc.) and the loaded state (`LoadedFrameTemplate`).

### 4.2. Parsing Logic
**File:** `src/utils/parseFrameTemplate.ts`

This file handles the "backend" logic of the frontend:

1.  **`parseFrameTemplateZip(file: File)`**:
    *   Uses `JSZip` to unzip the uploaded file.
    *   Reads `frame.json` and performs basic validation.
    *   Iterates through the `assets/` folder, converting images to Base64 Data URLs.
    *   Returns a `LoadedFrameTemplate` object containing the raw config + a map of asset filenames to data URLs.

2.  **`findBestColorVariant(...)`**:
    *   Matches card colors (e.g., from Scryfall) against `colorVariants` to find the most appropriate variant automatically. Handles exact matches (Guilds, Shards), single colors, gold, colorless, and default fallbacks.

3.  **`generateLayersFromTemplate(template, colorVariantId)`**:
    *   Takes a loaded template and a selected variant ID.
    *   **Frame Layers**: Iterates through `config.regions` merged with variant overrides.
        *   Converts MM coordinates to Pixels based on `DPI.edit`.
        *   Resolves nested masks (`alphaMask` preset paths).
    *   **Text Layers**: Iterates through `config.textFields` merged with variant overrides.
        *   Resolves `font` into `fontFamily` for the canvas.
        *   Resolves layout links (`layoutLink`) for dynamic text positioning (e.g. flavor text below oracle text).
        *   Initializes styles, formatting bounds, and exclusion zones.

### 4.3. User Interface
**File:** `src/components/FrameTemplateModal.tsx` / `src/store.ts`

*   **Upload**: Accepts `.zip` files via a file input.
*   **Preview**: Once loaded, shows template metadata.
*   **Variant Selection**: Auto-selected based on Scryfall data, or manually overridden.
*   **Application**:
    1.  Calls `generateLayersFromTemplate`.
    2.  **Clears existing layers** (via `useCardStore`).
    3.  Adds the new set of layers to the store.
    4.  Calls `evaluateLayerVisibility()` to immediately process all logic bindings.

## 5. Usage Flow

1.  User opens "Frame Templates" modal.
2.  User uploads a valid `.zip`.
3.  System parses JSON and loads assets into memory (Base64).
4.  Variant is automatically chosen or user selects a variant (e.g., "Red").
5.  System generates layers:
    *   Frame layers utilize the Base64 assets directly.
    *   Text layers are initialized with correct bounds, fonts, paragraph styles, and linked anchors.
6.  Old card content is replaced by the new template structure.
7.  Logic engine triggers `populate_text` and `show` actions based on active card data.
