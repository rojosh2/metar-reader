# METAR Reader

A Flask web application that fetches and decodes METAR weather reports from airports around the world, converting the cryptic aviation weather format into plain, easy-to-understand English.

## Features

- Enter any airport ICAO code to get current weather conditions
- Decodes METAR data into friendly, readable format
- Shows detailed information including:
  - Sky conditions
  - Temperature (in both Celsius and Fahrenheit)
  - Wind speed and direction
  - Visibility
  - Weather phenomena (rain, snow, fog, etc.)
  - Altimeter settings
- Beautiful, responsive user interface

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the Flask application:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

3. Enter a 4-letter ICAO airport code (e.g., KHIO, KJFK, KSEA) and click "Get Weather Report"

## Example Airport Codes

- KHIO - Portland-Hillsboro Airport, Oregon
- KJFK - John F. Kennedy International Airport, New York
- KSEA - Seattle-Tacoma International Airport, Washington
- KORD - O'Hare International Airport, Chicago
- KLAX - Los Angeles International Airport, California

## How It Works

The application:
1. Fetches real-time METAR data from aviationweather.gov API
2. Parses the METAR code using regex patterns
3. Converts each component (wind, temperature, visibility, etc.) into plain English
4. Displays both a friendly summary and detailed breakdown

## Project Structure

```
project2/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   ├── index.html        # Home page with airport code input
│   └── result.html       # Results page showing decoded weather
└── README.md             # This file
```

## Technologies Used

- Flask - Web framework
- Python requests - HTTP library for API calls
- Regular expressions - METAR parsing
- HTML/CSS - Frontend interface
