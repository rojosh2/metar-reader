# METAR Reader

A Flask web application that fetches and decodes METAR (Meteorological Aerodrome Report) weather data from airports worldwide, converting the cryptic aviation weather format into plain, easy-to-understand English.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)

## Features

- 🌍 **Global Coverage**: Access weather data from airports worldwide using ICAO codes
- 📊 **Comprehensive Decoding**: Translates all major METAR components including:
  - Wind speed and direction (with compass conversions)
  - Temperature and dewpoint (Celsius and Fahrenheit)
  - Sky conditions and cloud coverage
  - Visibility
  - Weather phenomena (rain, snow, fog, thunderstorms, etc.)
  - Altimeter settings
- 🕐 **Dual Time Display**: Shows observation time in both UTC and Israel time (IDT/IST)
- 🎨 **Beautiful Interface**: Clean, modern, responsive web design
- 📱 **Mobile Friendly**: Works seamlessly on desktop and mobile devices
- ⚡ **Real-time Data**: Fetches current METAR reports from Aviation Weather Center

## What is METAR?

METAR (Meteorological Aerodrome Report) is a standardized format used by airports worldwide to report weather conditions. While essential for aviation, METAR reports use cryptic codes that are difficult for non-pilots to understand.

**Example METAR:**
```
KJFK 172051Z 31008KT 10SM FEW250 23/14 A3012
```

**Decoded by this app:**
> Few clouds at 25000 feet. Temperature 23°C (73°F). Wind from the Northwest at 8 knots. Visibility 10 statute miles.

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/metar-reader.git
   cd metar-reader
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**

   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

   - On Windows:
     ```bash
     venv\Scripts\activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the Flask application:**
   ```bash
   python app.py
   ```

2. **Open your web browser and navigate to:**
   ```
   http://localhost:5000
   ```

3. **Enter a 4-letter ICAO airport code** (e.g., KJFK, KHIO, KSEA) and click "Get Weather Report"

4. **View the decoded weather information** in an easy-to-read format!

## Example Airport Codes

| Code | Airport | Location |
|------|---------|----------|
| KJFK | John F. Kennedy International | New York, USA |
| KLAX | Los Angeles International | Los Angeles, USA |
| KSEA | Seattle-Tacoma International | Seattle, USA |
| KORD | O'Hare International | Chicago, USA |
| KHIO | Portland-Hillsboro | Oregon, USA |
| EGLL | London Heathrow | London, UK |
| LFPG | Charles de Gaulle | Paris, France |
| RJTT | Tokyo Haneda | Tokyo, Japan |
| LLBG | Ben Gurion | Tel Aviv, Israel |

Find more airport codes at [AirNav.com](https://www.airnav.com/) or [World Airport Codes](https://www.world-airport-codes.com/).

## How It Works

1. **User Input**: Enter a 4-letter ICAO airport code
2. **API Request**: App fetches current METAR data from [Aviation Weather Center](https://aviationweather.gov/)
3. **Parsing**: Regular expressions extract each component from the METAR string
4. **Decoding**: Each code is translated into plain English:
   - Wind directions converted to compass bearings
   - Temperatures shown in both Celsius and Fahrenheit
   - Weather codes decoded (RA→rain, SN→snow, FG→fog, etc.)
   - Cloud heights calculated from coded values
5. **Display**: Results shown in both summary and detailed formats

## METAR Update Frequency

- **Routine Reports**: Airports typically issue METAR reports hourly (usually at :00 or :30 past the hour)
- **Special Reports (SPECI)**: Issued when significant weather changes occur between routine reports
- **API Updates**: Aviation Weather Center API cache updates every minute

**Note:** The observation time shown reflects when the weather was actually observed by the airport, not the current time.

## Project Structure

```
metar-reader/
├── app.py                 # Main Flask application with METAR decoding logic
├── requirements.txt       # Python dependencies
├── templates/
│   ├── index.html        # Home page with airport code input form
│   └── result.html       # Results page displaying decoded weather
├── .gitignore            # Git ignore file
└── README.md             # This file
```

## Technologies Used

- **Flask** - Lightweight Python web framework
- **Requests** - HTTP library for API calls
- **Regular Expressions** - METAR parsing and pattern matching
- **HTML/CSS** - Frontend interface with modern gradient design
- **Aviation Weather Center API** - Real-time METAR data source

## Development

### Running in Development Mode

The application runs in debug mode by default:

```bash
python app.py
```

### Running in Production

For production deployment, you should:

1. Set `debug=False` in `app.py`
2. Use a production WSGI server like Gunicorn:
   ```bash
   pip install gunicorn
   gunicorn app:app
   ```

## Contributing

Contributions are welcome! Here are some ways you can help:

- Report bugs or request features by opening an issue
- Submit pull requests to improve code or add features
- Improve documentation
- Add support for more timezone conversions
- Enhance the METAR decoder with additional weather codes

## License

This project is licensed under the MIT License - see below for details:

```
MIT License

Copyright (c) 2025 METAR Reader

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Acknowledgments

- Weather data provided by [NOAA Aviation Weather Center](https://aviationweather.gov/)
- METAR format based on WMO (World Meteorological Organization) standards
- Built with [Flask](https://flask.palletsprojects.com/)

## Support

If you encounter any issues or have questions:

1. Check existing [GitHub Issues](https://github.com/yourusername/metar-reader/issues)
2. Open a new issue with details about your problem
3. Include the airport code and error message if applicable

## Roadmap

Future enhancements being considered:

- [ ] Add support for TAF (Terminal Aerodrome Forecast) decoding
- [ ] Allow customizable timezone conversions (not just Israel time)
- [ ] Display weather trends from multiple reports
- [ ] Add weather condition icons/graphics
- [ ] Export decoded reports as PDF
- [ ] API endpoint for programmatic access
- [ ] Support for multiple airport codes in one request

---

**Made with ❤️ for aviation enthusiasts and weather geeks**
