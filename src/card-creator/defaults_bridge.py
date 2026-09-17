# Centralized configuration for default text field properties.
# This allows overriding font, fontSize, shrinkToFit, etc. for specific layer IDs.

DEFAULT_FIELD_CONFIGS = {
    "default": {
        # Default fallback for any layer
        "__fallback__": {
            "font": "Arial",
            "fontSize": 12,
            "fontColor": "#000000",
            "alignment": "left",
            "verticalAlign": "top",
            "shrinkToFit": True
        },
        "mana_cost_text_and_icons": {
            "fontSize": 15,
            "shrinkToFit": False,
            "alignment": "right",
            "font": "Mana"
        }
    },
    # Template-specific overrides can be defined here.
    "normal": {
    }
}

def get_layer_defaults(layer_id, template_name="default"):
    """
    Returns a dictionary of default formatting properties for a given layer_id.
    Prioritizes template-specific overrides before falling back to default core logic.
    """
    layer_id_lower = layer_id.lower()
    
    # Start with base fallback defaults
    defaults = DEFAULT_FIELD_CONFIGS["default"]["__fallback__"].copy()
    
    # Apply global defaults for the specific layer_id
    if layer_id_lower in DEFAULT_FIELD_CONFIGS["default"]:
        defaults.update(DEFAULT_FIELD_CONFIGS["default"][layer_id_lower])
        
    # Apply template-specific overrides
    if template_name in DEFAULT_FIELD_CONFIGS:
        if layer_id_lower in DEFAULT_FIELD_CONFIGS[template_name]:
            defaults.update(DEFAULT_FIELD_CONFIGS[template_name][layer_id_lower])
            
    return defaults
