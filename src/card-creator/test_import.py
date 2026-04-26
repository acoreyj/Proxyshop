import sys
from unittest.mock import MagicMock

# Mock photoshop modules
sys.modules['photoshop'] = MagicMock()
sys.modules['photoshop.api'] = MagicMock()
sys.modules['photoshop.api._artlayer'] = MagicMock()
sys.modules['photoshop.api._layerSet'] = MagicMock()

try:
    from src.templates.normal import NormalTemplate
    from src.enums.layers import LAYERS
    print("Successfully imported NormalTemplate!")
    print("LAYERS.TYPE_LINE_SHIFT:", LAYERS.TYPE_LINE_SHIFT)
except Exception as e:
    import traceback
    traceback.print_exc()
