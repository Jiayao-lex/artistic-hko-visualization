
# Artistic Hong Kong Weather Visualization (Pygame Edition)

This project transforms Hong Kong weather data (temperature and rainfall) into an artistic, animated visualization using Pygame. Temperature controls color and glowing particles, while rainfall drives water ripple lines and glowing effects.

## Features
- Fetches weather data from the Hong Kong Observatory API
- Processes and cleans data with pandas
- Visualizes data as dynamic animation using Pygame
- Temperature mode: glowing color particles
- Rainfall mode: water ripple lines with glow
- Interactive mode switch button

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
