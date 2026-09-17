import json
import os
import argparse
import re

def parse_multi_arg(arg_list):
    """Parse a list of arguments, splitting any comma-separated strings."""
    if not arg_list:
        return []
    parsed = []
    for item in arg_list:
        if ',' in item:
            parsed.extend([x.strip() for x in item.split(',') if x.strip()])
        else:
            parsed.append(item.strip())
    return parsed

def match_keys(keys, patterns):
    """Find keys that match any of the provided patterns (case-insensitive substring match)."""
    matched = []
    for key in keys:
        key_lower = key.lower()
        for pat in patterns:
            if pat.lower() in key_lower:
                matched.append(key)
                break
    return matched

def add_exclusion_zones(frame_path, target_patterns, source_patterns, field=None, condition="exists", value=None, action="show", output_path=None):
    if not os.path.exists(frame_path):
        print(f"Error: {frame_path} not found.")
        return False

    with open(frame_path, 'r', encoding='utf-8') as f:
        try:
            frame = json.load(f)
        except Exception as e:
            print(f"Error parsing JSON from {frame_path}: {e}")
            return False

    # 1. Gather all potential source layers from regions, textFields, and imageSlots
    all_layers = {}
    for section in ['regions', 'textFields', 'imageSlots']:
        if section in frame and isinstance(frame[section], dict):
            for lid, lcfg in frame[section].items():
                if isinstance(lcfg, dict) and 'x' in lcfg and 'y' in lcfg and 'width' in lcfg and 'height' in lcfg:
                    all_layers[lid] = lcfg

    # 2. Find matched source layers
    matched_sources_keys = match_keys(all_layers.keys(), source_patterns)
    if not matched_sources_keys:
        print(f"Warning: No source layers found matching patterns {source_patterns}")
        return False

    # 3. Calculate union bounding box of matched source layers
    pt_lefts = []
    pt_tops = []
    pt_rights = []
    pt_bottoms = []
    for lid in matched_sources_keys:
        layer = all_layers[lid]
        x = layer['x']
        y = layer['y']
        w = layer['width']
        h = layer['height']
        if w > 0 and h > 0:
            pt_lefts.append(x)
            pt_tops.append(y)
            pt_rights.append(x + w)
            pt_bottoms.append(y + h)

    if not pt_lefts:
        print(f"Warning: Found matching source layers {matched_sources_keys} but none have non-zero dimensions.")
        return False

    union_rect = {
        "x": round(min(pt_lefts), 2),
        "y": round(min(pt_tops), 2),
        "width": round(max(pt_rights) - min(pt_lefts), 2),
        "height": round(max(pt_bottoms) - min(pt_tops), 2)
    }

    print(f"Calculated union bounding box from sources {matched_sources_keys}:")
    print(f"  x={union_rect['x']}, y={union_rect['y']}, w={union_rect['width']}, h={union_rect['height']}")

    # 4. Find matched target textFields
    if 'textFields' not in frame or not isinstance(frame['textFields'], dict):
        print("Error: No 'textFields' section found in frame.")
        return False

    matched_targets = match_keys(frame['textFields'].keys(), target_patterns)
    if not matched_targets:
        print(f"Warning: No target text layers found matching patterns {target_patterns}")
        return False

    # 5. Build exclusion zone configuration
    zone = {
        "x": union_rect["x"],
        "y": union_rect["y"],
        "width": union_rect["width"],
        "height": union_rect["height"]
    }

    if field:
        # Build conditions (legacy/compatibility format)
        cond_obj = {}
        if condition == "exists":
            cond_obj = {"field": field, "exists": True}
        elif condition == "includes":
            cond_obj = {"field": field, "includes": value}
        elif condition == "includes_any":
            cond_obj = {"field": field, "includes_any": value if isinstance(value, list) else [value]}
        
        zone["conditions"] = {
            "scryfallField": cond_obj
        }
        
        # Build logic (modern format)
        logic_rule = {
            "action": action or "show",
            "apiField": field,
            "condition": condition
        }
        if value:
            # If value looks like a JSON array/list representation, parse it
            if isinstance(value, str) and value.startswith('[') and value.endswith(']'):
                try:
                    logic_rule["value"] = json.loads(value)
                except:
                    logic_rule["value"] = value
            else:
                logic_rule["value"] = value
        
        zone["logic"] = [logic_rule]

    # 6. Inject exclusion zone into target text fields
    updated_count = 0
    for tid in matched_targets:
        tf = frame['textFields'][tid]
        if 'exclusionZones' not in tf:
            tf['exclusionZones'] = []
        
        # Check if identical exclusion zone already exists to avoid duplication
        exists = False
        for ez in tf['exclusionZones']:
            if (ez.get('x') == zone['x'] and ez.get('y') == zone['y'] and 
                ez.get('width') == zone['width'] and ez.get('height') == zone['height']):
                exists = True
                break
        
        if not exists:
            tf['exclusionZones'].append(zone)
            updated_count += 1
            print(f"  -> Added exclusion zone to '{tid}'")
        else:
            print(f"  -> Exclusion zone already exists on '{tid}' (skipped)")

    if updated_count == 0:
        print("No changes made (exclusion zones already existed).")
        return True

    # 7. Write frame configuration back out
    if not output_path:
        output_path = frame_path

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(frame, f, indent=4, ensure_ascii=False)

    print(f"[Success] Successfully updated {output_path} with {updated_count} new exclusion zones.")
    return True

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Add exclusion zones to frame text layers based on the boundaries of other layers.")
    parser.add_argument("frame", help="Path to compiled frame.json")
    parser.add_argument("-t", "--target", action="append", required=True, help="Target text field pattern(s) to receive exclusion zone (e.g. rules, flavor). Comma-separated or multiple flags supported.")
    parser.add_argument("-s", "--source", action="append", required=True, help="Source layer pattern(s) to calculate boundaries from (e.g. pt_box). Comma-separated or multiple flags supported.")
    parser.add_argument("-f", "--field", help="Scryfall field to use in conditions/logic (e.g. power)")
    parser.add_argument("-c", "--condition", default="exists", help="Condition for exclusion zone logic (default: exists)")
    parser.add_argument("-v", "--value", help="Value to compare in condition (e.g. Creature or list in brackets)")
    parser.add_argument("-a", "--action", default="show", help="Logic action (default: show)")
    parser.add_argument("-o", "--output", help="Optional output path (default: in-place modification)")

    args = parser.parse_args()

    targets = parse_multi_arg(args.target)
    sources = parse_multi_arg(args.source)

    add_exclusion_zones(
        frame_path=args.frame,
        target_patterns=targets,
        source_patterns=sources,
        field=args.field,
        condition=args.condition,
        value=args.value,
        action=args.action,
        output_path=args.output
    )
