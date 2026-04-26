# Parsing PSD Templates in Proxyshop

Proxyshop uses a dynamic, data-driven approach to manage layer visibility and editing within Photoshop Documents (PSDs). This system allows a single "master" template file (e.g., `normal.psd`) to support thousands of card variations by mapping card data to specific layer names and groups.

## 1. The Core Components

The parsing and rendering process relies on three primary components:

*   **The Layout Object**: A data container (often derived from Scryfall) that holds the metadata for the card being rendered (e.g., `is_creature`, `is_legendary`, `mana_cost`, `identity`).
*   **Template Classes**: Python classes (found in `src/templates/`) that define the specific logic for different card treatments (e.g., `NormalTemplate`, `FullartTemplate`, `ClassicTemplate`).
*   **Layer Enums**: A standardized list of layer and group names (defined in `src/enums/layers.py`) that the Python code uses to find elements within the PSD.

## 2. Layer Identification (Mapping)

Templates use **Python properties** (usually decorated with `@cached_property`) to dynamically link card attributes to PSD layers. This happens via the `psd.getLayer()` utility, which searches for layers by name or path.

### Example: Rules Text Selection
The system decides which rules text layer to use based on whether the card is a creature:

```python
@cached_property
def text_layer_rules(self) -> Optional[ArtLayer]:
    if self.is_creature:
        return psd.getLayer(LAYERS.RULES_TEXT_CREATURE, self.text_group)
    return psd.getLayer(LAYERS.RULES_TEXT_NONCREATURE, self.text_group)
```

## 3. The Execution Lifecycle

When a card is rendered, the template class executes a series of tasks that govern which layers are shown, hidden, or edited.

### Phase A: Visibility (Enable Phase)
The `enable_frame_layers()` method is the core of the visibility logic. It iterates through identified layers and sets their `.visible` status to `True`.

*   **Conditional Visibility**: Checks flags like `is_creature` or `is_legendary` to enable PT boxes or legendary crowns.
*   **Dynamic Backgrounds**: Uses the card's color identity (e.g., "W", "BRG") to find the correct texture layer within the "Background" and "Pinlines" groups.
*   **State Management**: Any layer not explicitly targeted for the current card remains in its default state (usually hidden).

### Phase B: Editability (Format Phase)
Once the correct layers are visible, the `format_text_layers()` method populates them with data.

*   **TextField Objects**: The app generates a list of text fields (Name, Mana Cost, Typeline, etc.).
*   **Selective Editing**: If a card doesn't need a specific field (e.g., a non-creature doesn't need Power/Toughness), that field is simply omitted from the execution list.
*   **Reference Layers**: Hidden reference layers in the PSD (like `Textbox Reference`) are used as bounding boxes to scale and position the text correctly.

## 4. Logic Mapping Summary

| Card Attribute | Decision Logic | Effect in Photoshop |
| :--- | :--- | :--- |
| **Color Identity** | Identity strings ("W", "GUR", etc.) | Enables corresponding texture layers in Background/Pinlines. |
| **Card Type** | `is_creature` flag | Enables PT Box; switches to "Creature" rules text layer. |
| **Supertype** | `is_legendary` flag | Enables the Legendary Crown group. |
| **Subtype** | `is_land` flag | Routes search to the "Land" specific layer groups. |
| **Duality** | `is_mdfc` / `is_transform` | Switches to "Shifted" name and typeline layers to avoid overlap. |
| **Layout** | `color_indicator` status | Enables the Color Indicator icon layer. |

---

## 5. Troubleshooting Layer Misses

If a layer is failing to show or update:
1.  **Check the Enum**: Ensure the layer name in `src/enums/layers.py` matches the PSD layer name exactly.
2.  **Check the Group**: Verify the layer is located within the expected group (e.g., "Text and Icons" vs "Legal").
3.  **Check the Logic**: Verify the boolean flag in the `Layout` object is being set correctly (e.g., `is_creature` might be false for some peculiar cards).
