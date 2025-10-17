"""
METAR Reader - Flask Web Application

A web application that fetches and decodes METAR (Meteorological Aerodrome Report)
weather data from airports worldwide, converting the cryptic aviation format into
plain, easy-to-understand English.

Author: Created with Claude Code
License: MIT
"""

from flask import Flask, render_template, request
import requests
import re
from datetime import datetime, timezone

app = Flask(__name__)


def fetch_metar(airport_code):
    """
    Fetch METAR data from the Aviation Weather Center API.

    Args:
        airport_code (str): 4-letter ICAO airport code (e.g., 'KJFK', 'KHIO')

    Returns:
        str: Raw METAR text if successful, None if fetch fails or no data available

    Raises:
        None: All exceptions are caught and None is returned on error
    """
    url = f"https://aviationweather.gov/api/data/metar?ids={airport_code.upper()}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        metar_text = response.text.strip()

        # Check for empty or error responses
        if not metar_text or metar_text == "No errors" or "No METAR" in metar_text:
            return None

        return metar_text
    except requests.RequestException:
        # Return None for any network errors, timeouts, or HTTP errors
        return None


def decode_metar(metar_text):
    """
    Decode METAR text into human-readable components.

    METAR is a standardized format used by airports to report weather conditions.
    This function parses the cryptic codes and converts them to plain English.

    Args:
        metar_text (str): Raw METAR string (e.g., 'KJFK 172051Z 31008KT 10SM FEW250 23/14 A3012')

    Returns:
        dict: Dictionary containing decoded weather elements with keys:
            - raw: Original METAR text
            - airport: Airport ICAO code
            - time: Observation time in UTC and Israel time
            - wind: Wind direction and speed in plain English
            - visibility: Visibility distance
            - weather: Current weather phenomena (rain, snow, fog, etc.)
            - sky_condition: Cloud coverage and heights
            - temperature: Temperature in Celsius and Fahrenheit
            - dewpoint: Dewpoint in Celsius and Fahrenheit
            - altimeter: Altimeter setting in inches of mercury
        None: If metar_text is None or empty

    METAR Format Reference:
        - Airport code: 4-letter ICAO identifier
        - Time: DDHHMMz (day, hour, minute UTC)
        - Wind: DDDSSKT (direction in degrees, speed in knots)
        - Visibility: SM (statute miles) or meters
        - Weather: 2-letter codes (RA=rain, SN=snow, FG=fog, etc.)
        - Clouds: SKC/CLR/FEW/SCT/BKN/OVC + height in hundreds of feet
        - Temperature/Dewpoint: TT/DD in Celsius (M prefix = minus/negative)
        - Altimeter: Axxxx in inches Hg
    """
    if not metar_text:
        return None

    # Initialize decoded data structure
    decoded = {
        'raw': metar_text,
        'airport': '',
        'time': '',
        'wind': '',
        'visibility': '',
        'weather': '',
        'sky_condition': '',
        'temperature': '',
        'dewpoint': '',
        'altimeter': ''
    }

    parts = metar_text.split()

    # Parse airport code (always first element)
    if parts:
        decoded['airport'] = parts[0]

    # Parse observation time (format: DDHHMMz where DD=day, HH=hour, MM=minute, Z=Zulu/UTC)
    time_match = re.search(r'(\d{6})Z', metar_text)
    if time_match:
        time_str = time_match.group(1)
        day = time_str[:2]
        hour = int(time_str[2:4])
        minute = time_str[4:6]

        # Calculate Israel time zone offset
        # Israel observes daylight saving time (DST) from late March to late October
        # IST = UTC+2 (winter), IDT = UTC+3 (summer)
        now = datetime.now(timezone.utc)
        current_year = now.year

        # Find last Sunday of October (DST ends at 02:00 UTC)
        last_day_of_october = 31
        last_sunday_october = last_day_of_october
        while datetime(current_year, 10, last_sunday_october).weekday() != 6:  # 6 = Sunday
            last_sunday_october -= 1

        # Find DST start date (Friday before last Sunday of March at 02:00 UTC)
        last_day_of_march = 31
        last_sunday_march = last_day_of_march
        while datetime(current_year, 3, last_sunday_march).weekday() != 6:  # 6 = Sunday
            last_sunday_march -= 1
        dst_start_day = last_sunday_march - 2  # Friday before last Sunday

        # Create DST boundary datetimes
        dst_start = datetime(current_year, 3, dst_start_day, 2, 0, tzinfo=timezone.utc)
        dst_end = datetime(current_year, 10, last_sunday_october, 2, 0, tzinfo=timezone.utc)

        # Determine current timezone offset
        if dst_start <= now < dst_end:
            israel_offset = 3  # IDT (Israel Daylight Time, UTC+3)
            israel_tz = "IDT"
        else:
            israel_offset = 2  # IST (Israel Standard Time, UTC+2)
            israel_tz = "IST"

        # Calculate Israel time
        israel_hour = (hour + israel_offset) % 24

        decoded['time'] = f"Observed on day {day} at {hour}:{minute} UTC ({israel_hour}:{minute} {israel_tz})"

    # Parse wind (format: DDDSSKT or DDDSSKKT where DDD=direction, SS(K)=speed, KT=knots)
    # Can also be VRB for variable, and include gusts as Gxx
    wind_match = re.search(r'(\d{3}|VRB)(\d{2,3})(G\d{2,3})?(KT|MPS)', metar_text)
    if wind_match:
        direction = wind_match.group(1)
        speed = wind_match.group(2)
        gust = wind_match.group(3)
        unit = wind_match.group(4)

        # Decode wind direction
        if direction == "VRB":
            wind_dir = "variable direction"
        elif direction == "000":
            wind_dir = "calm"
        else:
            # Convert degrees to compass direction (16-point compass)
            deg = int(direction)
            directions = ["North", "North-Northeast", "Northeast", "East-Northeast",
                         "East", "East-Southeast", "Southeast", "South-Southeast",
                         "South", "South-Southwest", "Southwest", "West-Southwest",
                         "West", "West-Northwest", "Northwest", "North-Northwest"]
            idx = round(deg / 22.5) % 16
            wind_dir = f"from the {directions[idx]}"

        # Format speed with appropriate units
        speed_text = f"{int(speed)} {'knots' if unit == 'KT' else 'meters per second'}"

        # Build wind description
        if gust:
            gust_speed = gust[1:]  # Remove 'G' prefix
            decoded['wind'] = f"Wind {wind_dir} at {speed_text}, gusting to {gust_speed} {'knots' if unit == 'KT' else 'meters per second'}"
        elif wind_dir == "calm":
            decoded['wind'] = "Wind is calm"
        else:
            decoded['wind'] = f"Wind {wind_dir} at {speed_text}"

    # Parse visibility (format: ####SM for statute miles or #### for meters)
    vis_match = re.search(r'(\d{1,2})SM|(\d{4})\s', metar_text)
    if vis_match:
        if vis_match.group(1):
            decoded['visibility'] = f"Visibility {vis_match.group(1)} statute miles"
        elif vis_match.group(2):
            vis_meters = int(vis_match.group(2))
            decoded['visibility'] = f"Visibility {vis_meters} meters"

    # Parse weather phenomena using standard METAR weather codes
    # Codes can be combined (e.g., -RA = light rain, +TSRA = heavy thunderstorm with rain)
    weather_codes = {
        'RA': 'rain', 'SN': 'snow', 'FG': 'fog', 'BR': 'mist',
        'HZ': 'haze', 'DZ': 'drizzle', 'TS': 'thunderstorm',
        'SH': 'showers', 'FZ': 'freezing', 'MI': 'shallow',
        'PR': 'partial', 'BC': 'patches', 'BL': 'blowing',
        'DR': 'drifting', '+': 'heavy', '-': 'light'
    }

    weather_items = []
    # Pattern matches weather groups (intensity + descriptor + phenomenon)
    weather_pattern = r'(?:^|\s)([-+]?(?:MI|PR|BC|DR|BL|SH|TS|FZ)?(?:DZ|RA|SN|SG|IC|PL|GR|GS|UP|BR|FG|FU|VA|DU|SA|HZ|PY|PO|SQ|FC|SS|DS)+)(?:\s|$)'
    for match in re.finditer(weather_pattern, metar_text):
        wx = match.group(1)
        decoded_wx = []

        # Decode each 2-letter or 1-letter code in the weather group
        i = 0
        while i < len(wx):
            found = False
            # Try 2-letter codes first, then 1-letter
            for length in [2, 1]:
                if i + length <= len(wx):
                    code = wx[i:i+length]
                    if code in weather_codes:
                        decoded_wx.append(weather_codes[code])
                        i += length
                        found = True
                        break
            if not found:
                i += 1

        if decoded_wx:
            weather_items.append(' '.join(decoded_wx))

    if weather_items:
        decoded['weather'] = 'Weather: ' + ', '.join(weather_items)

    # Parse sky conditions (cloud coverage and heights)
    # SKC=sky clear, CLR=clear, FEW=1-2 oktas, SCT=3-4, BKN=5-7, OVC=8
    # Height is in hundreds of feet (e.g., 050 = 5,000 feet)
    sky_pattern = r'(SKC|CLR|FEW|SCT|BKN|OVC)(\d{3})?'
    sky_conditions = []
    for match in re.finditer(sky_pattern, metar_text):
        condition = match.group(1)
        height = match.group(2)

        # Map code to readable description
        sky_text = {
            'SKC': 'Sky clear',
            'CLR': 'Clear',
            'FEW': 'Few clouds',
            'SCT': 'Scattered clouds',
            'BKN': 'Broken clouds',
            'OVC': 'Overcast'
        }.get(condition, condition)

        if height:
            height_feet = int(height) * 100  # Convert to actual feet
            sky_conditions.append(f"{sky_text} at {height_feet} feet")
        else:
            sky_conditions.append(sky_text)

    if sky_conditions:
        decoded['sky_condition'] = ', '.join(sky_conditions)

    # Parse temperature and dewpoint (format: TT/DD where M prefix indicates negative)
    # Temperature is in Celsius; we convert to Fahrenheit for convenience
    temp_match = re.search(r'\s(M?\d{2})/(M?\d{2})\s', metar_text)
    if temp_match:
        temp = temp_match.group(1)
        dewpoint = temp_match.group(2)

        # Convert temperature (M = minus/negative)
        temp_c = int(temp.replace('M', '-'))
        temp_f = round(temp_c * 9/5 + 32)
        decoded['temperature'] = f"Temperature {temp_c}°C ({temp_f}°F)"

        # Convert dewpoint
        dew_c = int(dewpoint.replace('M', '-'))
        dew_f = round(dew_c * 9/5 + 32)
        decoded['dewpoint'] = f"Dewpoint {dew_c}°C ({dew_f}°F)"

    # Parse altimeter setting (format: Axxxx in inches of mercury)
    # Example: A3012 = 30.12 inHg
    alt_match = re.search(r'A(\d{4})', metar_text)
    if alt_match:
        alt_value = alt_match.group(1)
        alt_inhg = f"{alt_value[:2]}.{alt_value[2:]}"
        decoded['altimeter'] = f"Altimeter {alt_inhg} inHg"

    return decoded


def create_summary(decoded):
    """
    Create a concise, friendly plain-English weather summary.

    Takes the decoded METAR components and combines them into a natural-language
    summary suitable for display to end users who aren't familiar with aviation
    weather reporting.

    Args:
        decoded (dict): Dictionary of decoded METAR components from decode_metar()

    Returns:
        str: A single-sentence summary combining key weather elements
        None: If decoded is None or empty

    Example:
        "Clear. Temperature 23°C (73°F). Wind from the Northwest at 8 knots.
        Visibility 10 statute miles."
    """
    if not decoded:
        return None

    summary_parts = []

    # Build summary from most important elements
    # Order: sky condition, weather, temperature, wind, visibility

    if decoded['sky_condition']:
        summary_parts.append(decoded['sky_condition'])

    if decoded['weather']:
        # Remove "Weather:" prefix for more natural reading
        summary_parts.append(decoded['weather'].replace('Weather: ', ''))

    if decoded['temperature']:
        summary_parts.append(decoded['temperature'])

    if decoded['wind']:
        summary_parts.append(decoded['wind'])

    if decoded['visibility']:
        summary_parts.append(decoded['visibility'])

    return '. '.join(summary_parts) + '.'


# Flask Routes

@app.route('/')
def index():
    """
    Render the home page with airport code input form.

    Returns:
        str: Rendered HTML template for index page
    """
    return render_template('index.html')


@app.route('/metar', methods=['POST'])
def get_metar():
    """
    Handle METAR lookup request from form submission.

    Validates the airport code, fetches METAR data, decodes it, and displays
    the results. Returns to index page with error message if validation or
    fetch fails.

    Form Parameters:
        airport_code (str): 4-letter ICAO airport code from user input

    Returns:
        str: Rendered HTML template (result.html on success, index.html on error)
    """
    # Get and sanitize user input
    airport_code = request.form.get('airport_code', '').strip().upper()

    # Validate airport code
    if not airport_code:
        return render_template('index.html', error="Please enter an airport code")

    if len(airport_code) != 4:
        return render_template('index.html', error="Airport code should be 4 characters (e.g., KHIO)")

    # Fetch METAR data
    metar_text = fetch_metar(airport_code)

    if not metar_text:
        return render_template('index.html',
                             error=f"Could not fetch METAR for {airport_code}. Please check the airport code.")

    # Decode METAR and create summary
    decoded = decode_metar(metar_text)
    summary = create_summary(decoded)

    # Display results
    return render_template('result.html',
                         airport_code=airport_code,
                         raw_metar=metar_text,
                         decoded=decoded,
                         summary=summary)


# Application entry point
if __name__ == '__main__':
    # Run Flask development server
    # Note: debug=True should be changed to False in production
    app.run(debug=True)
