from src.models.spot import SpotSize

# Number of floors
NUM_FLOORS: int = 3

# Spots per floor per size
SPOTS_PER_FLOOR: dict[SpotSize, int] = {
    SpotSize.SMALL: 10,    # motorcycle spots
    SpotSize.MEDIUM: 20,   # car spots
    SpotSize.LARGE: 5,     # truck spots
}
