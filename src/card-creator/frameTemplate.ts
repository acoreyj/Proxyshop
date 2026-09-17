// Frame Template Types
import type { LayerStyles } from "./layerStyles";

export interface LogicRule {
	action: "show" | "populate_text";
	apiField: string | string[];
	condition?: "exists" | "includes" | "includes_any" | "hasContent";
	value?: string | string[];
	format?: string;
	invert?: boolean;
}

/**
 * Asset override definition
 * Allows overriding any property of the original RegionConfig
 */
export type AssetOverride = Partial<RegionConfig> & {
	path: string; // The asset filename
};

/**
 * Color variant definition for a frame
 * Maps region IDs to asset filenames for this color
 *
 * For two-color (Guild) variants, specify the `colors` array with the two color letters.
 * Example: { displayName: "Azorius", colors: ["W", "U"], assets: {...} }
 */
export interface ColorVariant {
	displayName: string;
	colors?: string[]; // Optional: Color codes for this variant (e.g., ["W", "U"] for Azorius)
	assets: Record<string, string | AssetOverride>; // regionId -> asset filename OR override object
	textFields?: Record<string, TextFieldConfig | Partial<TextFieldConfig>>; // fieldId -> config (addition) OR partial config (override)
}

/**
 * Region definition - where an image asset is positioned
 */
export interface RegionConfig {
	x: number; // Position in mm from top-left (including bleed)
	y: number;
	width: number; // Dimensions in mm
	height: number;
	zIndex: number; // Layer stacking order
	blendMode?: string; // Optional: normal, multiply, screen, etc.
	opacity?: number; // Default opacity (0-1)
	description?: string;

	// Filters
	brightness?: number; // 0-2 (default 1)
	contrast?: number; // -100 to 100 (default 0)

	// Clip Mask
	clip?: {
		x: number; // Offset from layer's x position (mm)
		y: number; // Offset from layer's y position (mm)
		width: number; // Clip region width (mm)
		height: number; // Clip region height (mm)
	};

	// Gradient Mask
	mask?: {
		type: "linear" | "radial";
		start: { x: number; y: number }; // 0-1 relative to mask bounds
		end: { x: number; y: number }; // 0-1 relative to mask bounds
		stops: Array<{ offset: number; alpha: number }>; // Alpha values for gradient
	};

	// PNG Alpha Mask
	alphaMask?: string; // Path to asset (e.g. "assets/mask.png") or preset (e.g. "presets/hg-mask-1.png")
	alphaMaskTransform?: {
		x: number; // in mm, relative to layer
		y: number; // in mm, relative to layer
		width: number; // in mm
		height: number; // in mm
		rotation?: number;
		lockAspectRatio: boolean;
	};

	// Declarative logic rules for data binding and conditional display
	logic?: LogicRule[];

	// Layer Styles
	styles?: LayerStyles;
}

/**
 * Text field definition - where text is placed and how it's styled
 */
export interface TextFieldConfig {
	x: number; // Position in mm
	y: number;
	width: number; // Bounding box dimensions in mm
	height: number;
	role?: "name" | "cost" | "type" | "rules" | "flavor" | "author" | "pt" | "loyalty";
	font?: string; // Default font family
	fontSize?: number; // Default font size in points
	fontColor?: string; // Default text color (hex)
	alignment?: "left" | "center" | "right" | "justified";
	verticalAlign?: "top" | "middle" | "bottom";
	shrinkToFit?: boolean; // Auto-reduce font size if text overflows
	singleLineAutoFit?: boolean; // Auto-reduce font size to fit on one line (no wrap)
	verticalCenterIfSingleLine?: boolean; // Vertically center text if it fits on a single line
	uppercase?: boolean; // Force all text to uppercase
	maxLines?: number; // Optional line limit
	lineHeight?: number; // Line spacing multiplier
	strokeColor?: string; // Optional text outline color
	strokeWidth?: number; // Outline width in pixels
	letterSpacing?: number; // Letter spacing in pixels
	symbolFontSize?: number; // Optional override for symbol font size
	symbolVerticalOffset?: number; // Optional vertical offset for symbols
	paragraphSpacing?: number; // Multiplier for paragraph spacing (optional, defaults to auto/dynamic)
	parseSymbols?: boolean; // Parse mana symbols
	defaultText?: string; // Default text content if set
	layoutLink?: {
		mode: "below";
		anchorFieldId: string; // References another text field key in frame.json
		gap?: number; // Vertical spacing in mm (default 0)
	};

	// Exclusion Zone (Text wrapping)
	exclusionZones?: Array<{
		x: number;
		y: number;
		width: number;
		height: number;
		logic?: LogicRule[];
	}>;
	/** @deprecated Use exclusionZones instead */
	exclusionZone?: {
		x: number;
		y: number;
		width: number;
		height: number;
	};

	// Declarative logic rules for data binding and conditional display
	logic?: LogicRule[];

	// Layer Styles
	styles?: LayerStyles;
}

/**
 * Additional frame settings
 */
export interface FrameSettings {
	artBoxClip?: string; // Region ID to use as art clipping mask
	defaultColor?: string; // Default color variant to apply
	supportsHybrid?: boolean;
	supportsFullArt?: boolean;
	ptBox?: {
		x: number;
		y: number;
		width: number;
		height: number;
	};
	loyaltyBox?: {
		x: number;
		y: number;
		width: number;
		height: number;
	};
	setSymbolRegion?: {
		x: number;
		y: number;
		maxWidth: number;
		maxHeight: number;
	};
}

/**
 * Image slot definition - placeholder for user-uploaded art
 */
export interface ImageSlotConfig {
	x: number; // mm
	y: number; // mm
	width: number; // mm
	height: number; // mm
	zIndex?: number; // Layer stacking order
	opacity?: number; // Default opacity (0-1)
	blendMode?: string; // Optional: normal, multiply, screen, etc.

	// Filters
	brightness?: number; // 0-2 (default 1)
	contrast?: number; // -100 to 100 (default 0)

	// Gradient Mask
	mask?: {
		type: "linear" | "radial";
		start: { x: number; y: number }; // 0-1 relative to mask bounds
		end: { x: number; y: number }; // 0-1 relative to mask bounds
		stops: Array<{ offset: number; alpha: number }>; // Alpha values for gradient
	};

	// Clip Mask
	clip?: {
		x: number; // Offset from layer's x position (mm)
		y: number; // Offset from layer's y position (mm)
		width: number; // Clip region width (mm)
		height: number; // Clip region height (mm)
	};

	// PNG Alpha Mask
	alphaMask?: string; // Path to asset or preset
	alphaMaskTransform?: {
		x: number; // in mm, relative to layer
		y: number; // in mm, relative to layer
		width: number; // in mm
		height: number; // in mm
		rotation?: number;
		lockAspectRatio: boolean;
	};

	// Declarative logic rules for data binding and conditional display
	logic?: LogicRule[];

	// Layer Styles
	styles?: LayerStyles;
}

/**
 * Main frame template configuration (frame.json schema)
 */
export interface FrameTemplateConfig {
	name: string;
	version: string;
	author?: string;
	colorVariants: Record<string, ColorVariant>;
	regions: Record<string, RegionConfig>;
	textFields?: Record<string, TextFieldConfig>;
	imageSlots?: Record<string, ImageSlotConfig>;
	settings?: FrameSettings;
}

/**
 * Parsed frame template with loaded assets as data URLs
 */
export interface LoadedFrameTemplate {
	config: FrameTemplateConfig;
	assets: Record<string, string>; // filename -> data URL
}
