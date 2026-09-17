import json
import os
import argparse
import re
from collections import defaultdict

def sanitize_id(name):
    safe_name = re.sub(r'[^a-zA-Z0-9]', '_', name.strip().lower())
    safe_name = re.sub(r'_+', '_', safe_name).strip('_')
    return safe_name

from logic_bridge import resolve_layer_logic
from defaults_bridge import get_layer_defaults

def map_font_name(font_name, is_flavor=False):
    if not font_name:
        return font_name
        
    font_lower = font_name.lower().replace("-", "").replace(" ", "")
    
    if "plantin" in font_lower:
        if "semi" in font_lower or "smbd" in font_lower:
            return "PlantinMTProSemiBdIt"
        elif "bold" in font_lower:
            return "PlantinMTProBold"
        elif "italic" in font_lower or "it" in font_lower:
            return "PlantinMTProIt"
        else:
            return "PlantinMTProIt" if is_flavor else "PlantinMTProRg"
    elif "belerensmallcaps" in font_lower or "smallcaps" in font_lower:
        return "Beleren Small Caps"
    elif "beleren" in font_lower:
        return "Beleren"
    elif "matrix" in font_lower:
        return "Matrix"
    elif "mana" in font_lower:
        return "Mana"
    elif "proxyglyph" in font_lower:
        return "Proxyglyph"
        
    # Fallback default if not in the known list
    return "Beleren"


def generate_frame_json(metadata_path, output_path=None):
    if not os.path.exists(metadata_path):
        print(f"Error: {metadata_path} not found.")
        return

    with open(metadata_path, 'r', encoding='utf-8') as f:
        layers = json.load(f)

    # Extract template name from the parent directory
    template_dir_name = os.path.basename(os.path.dirname(metadata_path))

    max_right = max([layer.get('bbox', {}).get('right', 0) for layer in layers])
    scale = 69.0 / max_right if max_right > 0 else (69.0 / 3264.0)



    regions = {}
    textFields = {}
    imageSlots = {}
    
    # Maps for building variants
    static_assets = {} # region_id -> image_path
    variant_assets = defaultdict(dict) # variant_id -> { region_id: image_path }
    variant_names_original = {} # variant_id -> Original Name
    
    total_layers = len(layers)

    for layer in layers:
        # Use text_box dimensions if available (logical bounds), fallback to bbox (pixel bounds)
        source_box = layer.get('text_box', layer.get('bbox', {}))
        
        x = round(source_box.get('left', 0) * scale, 2)
        y = round(source_box.get('top', 0) * scale, 2)
        width = round(source_box.get('width', 0) * scale, 2)
        height = round(source_box.get('height', 0) * scale, 2)

        z_index = total_layers - layer['index']
        opacity = round(layer.get('opacity', 255) / 255.0, 2)

        if layer['type'] == 'type':
            layer_id = sanitize_id(layer['name'] + "_" + layer['folder_path'] if layer['folder_path'] else layer['name'])
            
            full_name = (layer['name'] + "_" + layer['folder_path']) if layer['folder_path'] else layer['name']
            logic_fields = resolve_layer_logic(full_name, template_name=template_dir_name)
            
            if not logic_fields:
                defaults = get_layer_defaults(layer_id, template_dir_name)
                field_data = {
                    "x": x, "y": y, "width": width, "height": height,
                    **defaults
                }
                if layer.get('font_name'):
                    if "mana_cost" in layer_id.lower():
                        field_data['font'] = "Mana"
                    else:
                        is_flavor = "flavor" in layer_id.lower()
                        field_data['font'] = map_font_name(layer['font_name'], is_flavor)
                if layer.get('font_color'):
                    field_data['fontColor'] = layer['font_color']
                if layer.get('font_alignment'):
                    field_data['alignment'] = layer['font_alignment']

                
                textFields[layer_id] = field_data
            else:
                for lf in logic_fields:
                    suffix = lf.get("name_suffix", "")
                    actual_layer_id = f"{layer_id}_{sanitize_id(suffix)}" if suffix else layer_id
                    
                    defaults = get_layer_defaults(actual_layer_id, template_dir_name)
                    field_data = {
                        "x": x, "y": y, "width": width, "height": height,
                        **defaults
                    }
                    if layer.get('font_name'):
                        if "mana_cost" in actual_layer_id.lower():
                            field_data['font'] = "Mana"
                        else:
                            is_flavor = "flavor" in actual_layer_id.lower()
                            field_data['font'] = map_font_name(layer['font_name'], is_flavor)
                    if layer.get('font_color'):
                        field_data['fontColor'] = layer['font_color']
                    if layer.get('font_alignment'):
                        field_data['alignment'] = layer['font_alignment']
                    if lf.get("logic"):
                        field_data["logic"] = lf["logic"]
                    
                    if lf.get("verticalCenterIfSingleLine"):
                        field_data["verticalCenterIfSingleLine"] = lf["verticalCenterIfSingleLine"]
                    
                    if lf.get("uppercase"):
                        field_data["uppercase"] = lf["uppercase"]
                    
                    if lf.get("layoutLink"):
                        link = lf["layoutLink"].copy()
                        anchor = link.get("anchorFieldId")
                        if anchor:
                            # Resolve relative anchor IDs (suffixes) to full field IDs
                            link["anchorFieldId"] = f"{layer_id}_{sanitize_id(anchor)}"
                        field_data["layoutLink"] = link


                    textFields[actual_layer_id] = field_data
        elif 'image_path' in layer:
            layer_name_lower = layer['name'].lower()
            if layer_name_lower in ['art frame', 'full art frame']:
                image_slot_id = sanitize_id(layer['name'])
                imageSlots[image_slot_id] = {
                    "x": x, "y": y, "width": width, "height": height,
                    "zIndex": z_index, "opacity": opacity, "blendMode": layer.get('blendMode', 'normal')
                }
                continue

            # Determine if this belongs to a variant group or is static
            folder_path = layer.get('folder_path', '')
            
            if not folder_path:
                # Static region
                base_region_id = sanitize_id(layer['name'])
                region_logics = resolve_layer_logic(layer['name'], template_name=template_dir_name)
                
                if not region_logics:
                    if base_region_id not in regions:
                        regions[base_region_id] = {
                            "x": x, "y": y, "width": width, "height": height,
                            "zIndex": z_index, "opacity": opacity, "blendMode": "normal",
                            "description": layer['name']
                        }
                        if 'pt_box' in base_region_id or 'pt box' in base_region_id.replace('_', ' '):
                            regions[base_region_id]["zIndex"] += 1000
                    static_assets[base_region_id] = layer['image_path']
                else:
                    for rl in region_logics:
                        suffix = rl.get("name_suffix", "")
                        actual_region_id = f"{base_region_id}_{sanitize_id(suffix)}" if suffix else base_region_id
                        
                        if actual_region_id not in regions:
                            regions[actual_region_id] = {
                                "x": x, "y": y, "width": width, "height": height,
                                "zIndex": z_index, "opacity": opacity, "blendMode": "normal",
                                "description": layer['name']
                            }
                            if rl.get("logic"):
                                regions[actual_region_id]["logic"] = rl["logic"]
                            if 'pt_box' in actual_region_id or 'pt box' in actual_region_id.replace('_', ' '):
                                regions[actual_region_id]["zIndex"] += 1000
                        static_assets[actual_region_id] = layer['image_path']
            else:
                # Variant region
                folder_path = layer.get('folder_path', '')
                base_region_id = sanitize_id(folder_path)
                variant_name = layer['name']
                variant_id = sanitize_id(variant_name)
                variant_names_original[variant_id] = variant_name
                
                # Register region if not exists (using the first variant's bbox as standard)
                region_logics = resolve_layer_logic(folder_path, template_name=template_dir_name) # Use folder path for variant groups
                
                if not region_logics:
                    if base_region_id not in regions:
                        regions[base_region_id] = {
                            "x": x, "y": y, "width": width, "height": height,
                            "zIndex": z_index, "opacity": opacity, "blendMode": "normal",
                            "description": folder_path
                        }
                        if 'pt_box' in base_region_id or 'pt box' in base_region_id.replace('_', ' '):
                            regions[base_region_id]["zIndex"] += 1000
                    variant_assets[variant_id][base_region_id] = layer['image_path']
                else:
                    for rl in region_logics:
                        suffix = rl.get("name_suffix", "")
                        actual_region_id = f"{base_region_id}_{sanitize_id(suffix)}" if suffix else base_region_id
                        
                        if actual_region_id not in regions:
                            regions[actual_region_id] = {
                                "x": x, "y": y, "width": width, "height": height,
                                "zIndex": z_index, "opacity": opacity, "blendMode": "normal",
                                "description": folder_path
                            }
                            if rl.get("logic"):
                                regions[actual_region_id]["logic"] = rl["logic"]
                            if 'pt_box' in actual_region_id or 'pt box' in actual_region_id.replace('_', ' '):
                                regions[actual_region_id]["zIndex"] += 1000
                        
                        variant_assets[variant_id][actual_region_id] = layer['image_path']

    # Now assemble the colorVariants
    colorVariants = {}
    
    # If we found no variants at all, we create a 'default' variant
    if not variant_assets:
        colorVariants["default"] = {
            "displayName": "Default",
            "colors": [],
            "assets": static_assets
        }
    else:
        for v_id, v_assets in variant_assets.items():
            # Combine static assets with this variant's specific assets
            combined_assets = {**static_assets, **v_assets}
            
            # Simple color parsing from common naming (e.g., "UB", "W", "Red")
            colors = []
            name_upper = v_id.upper()
            if len(name_upper) <= 3:
                for char in name_upper:
                    if char in ['W', 'U', 'B', 'R', 'G']:
                        colors.append(char)
            
            colorVariants[v_id] = {
                "displayName": variant_names_original[v_id],
                "colors": colors,
                "assets": combined_assets
            }

    template_name = template_dir_name.replace('_', ' ').title()

    frame_config = {
        "name": f"{template_name} Template",
        "version": "1.0.0",
        "author": "Generated by Script",
        "settings": {
            "defaultColor": list(colorVariants.keys())[0] if colorVariants else "default",
            "supportsHybrid": False,
        },
        "regions": regions,
        "textFields": textFields,
        "imageSlots": imageSlots,
        "colorVariants": colorVariants
    }

    if not output_path:
        output_path = os.path.join(os.path.dirname(metadata_path), "frame.json")

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(frame_config, f, indent=4, ensure_ascii=False)
    
    print(f"[Success] Generated {output_path}")
    print(f"  - Regions: {len(regions)}")
    print(f"  - Text Fields: {len(textFields)}")
    print(f"  - Variants: {len(colorVariants)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("metadata", help="Path to the extracted metadata.json file")
    parser.add_argument("-o", "--output", help="Optional output path")
    args = parser.parse_args()
    generate_frame_json(args.metadata, args.output)
