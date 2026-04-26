# Step-by-Step Template & Layer Logic Guide

This document provides a detailed walkthrough of how Proxyshop processes card data (primarilly from Scryfall) to determine which layers to use within a PSD template like `src/templates/normal.py`.

---

## Phase 1: Data Ingestion & Layout Mapping
The process begins when an art file is processed by `src/layouts.py`.

1.  **Scryfall Search**: The app uses the filename (and optional tags like `[set]` or `{number}`) to fetch JSON data from the Scryfall API.
2.  **Layout Assignment**: The `assign_layout` function looks at the Scryfall `layout` field (e.g., "normal", "transform", "mdfc") and instantiates a corresponding `Layout` object (e.g., `NormalLayout`).
3.  **Frame Analysis**: Upon initialization, the layout object calls `get_frame_details(card)` from `src/frame_logic.py`. This is the most critical step for determining layer "identities".

### Frame Logic Rules (The "Identity" Step)
`frame_logic.py` runs a series of checks to decide what the **Background**, **Pinlines**, and **Twins** (Name/Title boxes) should be:

*   **Land Check**:
    *   If the card is a Land, it parses the `type_line` for basic types (Plains, Island, etc.).
    *   It scans the `oracle_text` for "Fetch" logic (e.g., "Search your library for a Forest") or mana production logic (e.g., "{T}: Add {G}").
    *   Results are mapped to `LAYERS.LAND` or specific color identities.
*   **Non-Land Check**:
    *   **Color Identity**: It determines the primary colors from the mana cost, color indicator, or oracle text (e.g., for Transguild Courier).
    *   **Devoid/Colorless**: If "Devoid" is in the text or the card has no colors, it maps to `LAYERS.COLORLESS` or `LAYERS.ARTIFACT`.
    *   **Hybrid Logic**: If the mana cost contains *only* hybrid symbols (e.g., `{W/U}`), it flags a Hybrid frame.
    *   **Type Swaps**:
        *   If "Vehicle" is in the type line -> Background = `LAYERS.VEHICLE`.
        *   If "Artifact" is in the type line -> Background = `LAYERS.ARTIFACT`.
        *   If 2+ colors and not hybrid -> Background = `LAYERS.GOLD`.

---

## Phase 2: Template Selection
Once the `Layout` object is ready, the app prepares for rendering.

1.  **Template Routing**: The `BaseTemplate.__new__` method calls `get_template_route(layout)`.
2.  **Class Matching**: It looks at the layout's `frame_effects` and `type_line` to see if a specialized class in `src/templates/normal.py` is required:
    *   Contains "nyxtouched"? -> `NyxMod` / `M15Template`.
    *   Contains "companion"? -> `CompanionMod`.
    *   Is Full-Art or Showcase? -> `FullartTemplate` or `StargazingTemplate`.
    *   Is Kaladesh Masterpiece? -> `InventionTemplate`.

---

## Phase 3: The Execution Lifecycle (Step-by-Step)
When `template.execute()` is called, the following steps happen in order:

### Step 1: Pre-Render (`process_layout_data`)
- Clean up text strings.
- Strip reminder text or flavor text if the user's settings require it.

### Step 2: PSD Loading
- Opens the PSD file defined by the layout (usually `normal.psd`).

### Step 3: Artwork Loading (`load_artwork`)
- Imports the user provided art file.
- Scaled and positioned using "Art Frame" reference layers in the PSD.
- If the art doesn't fill the frame, "Content-Aware Fill" or "Generative Fill" is triggered.

### Step 4: Layer Enabling (`enable_frame_layers`)
This is where the **Visibility Rules** from `normal.psd` and `normal.py` are applied:

1.  **Twins**: Sets `self.twins_layer.visible = True`. The `twins_layer` property previously used the identity (e.g., "W", "Gold") to find the specific layer.
2.  **Pinlines**: Sets `self.pinlines_layer.visible = True`.
3.  **Background**: Sets `self.background_layer.visible = True`.
4.  **PT Box**: If `is_creature` is True, it enables the `pt_layer`.
5.  **Collector Info**: Based on the `CollectorMode` setting, it reveals/hides layers in the "Legal" group (Artist, Set, Collector Number).
6.  **Special Overlays**:
    *   If `is_legendary`, it calls `enable_crown()` to show the crown layer and swap the "Normal Border" for the "Legendary Border".
    *   If `is_nyx`, it enables the starry Nyx overlay layers.

### Step 5: Text Formatting (`format_text_layers`)
The app goes through the list of identified text layers and updates their content:
1.  **Card Name**: Puts `layout.name` into the name layer. If it's a DFC, it uses `NAME_SHIFT`.
2.  **Mana Cost**: Injects symbols into the `MANA_COST` layer.
3.  **Typeline**: Injects `layout.type_line`.
4.  **Rules Text**: Uses `FormattedTextArea` to process the `oracle_text`. It handles mana icons, italics for flavor text, and auto-scaling to fit the box.

### Step 6: Triggered Hooks
Some templates have specific "after-render" tweaks:
- **Creature Hook**: Adjusts positioning if the PT box is present.
- **Mana Hook**: Adjusts the mana cost position if "Large" symbols (like Phyrexian mana) are used.

### Step 7: Saving
- The final document is saved as a PNG, JPG, or PSD based on user configuration.
- The document is then "Reset" to its original state (hiding all dynamic layers) to ready it for the next card in the batch.
