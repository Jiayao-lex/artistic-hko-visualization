
# Artistic Hong Kong Weather Visualization (Pygame Edition)

This project transforms Hong Kong weather data into an interactive, animated art piece using Pygame. The visualization features dynamic tentacle-like waves with glowing eyes that follow your mouse cursor, creating an organic, living representation of Hong Kong's weather patterns.

## Features
- Fetches real-time weather data from the Hong Kong Observatory API
- Processes temperature and rainfall data with pandas
- Creates animated tentacle waves that respond to weather conditions
- Interactive eyes on tentacle tips that track mouse movement
- Dynamic color schemes that change daily
- Weather-driven animation speeds and tentacle lengths
- Left-click center to advance through weather days
- Right-click to pause/resume wave animations

## Usage
1. Install dependencies: `pip install -r requirements.txt`
2. Run the main script: `python main_pygame.py`

## Requirements
- Python 3.8+
- pandas
- requests
- pygame

## Customization
You can modify the visualization style in `main_pygame.py` to experiment with different artistic effects.

## References
- [Hong Kong Observatory API](https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType=fnd&lang=en)
- [Pygame Documentation](https://www.pygame.org/docs/)
