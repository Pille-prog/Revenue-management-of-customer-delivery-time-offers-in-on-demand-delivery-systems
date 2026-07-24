from .base import StateFeaturesExtractor
from .v0 import StateFeaturesExtractorV0
from .v1 import StateFeaturesExtractorV1
from .HardTW import StateFeaturesExtractor_HardTW
from .EnhancedTW import StateFeaturesExtractor_EnhancedTW


STATE_FEATURES_EXTRACTORS = {
    "v0": StateFeaturesExtractorV0,
    "v1": StateFeaturesExtractorV1,
    "HardTW": StateFeaturesExtractor_HardTW,
    "EnhancedTW": StateFeaturesExtractor_EnhancedTW
}
