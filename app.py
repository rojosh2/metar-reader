from flask import Flask, render_template, request
import requests
import re
from datetime import datetime, timezone

app = Flask(__name__)

def fetch_metar(airport_code):
    """Fetch METAR data from aviationweather.gov API"""
    url = f"https://aviationweather.gov/api/data/metar?ids={airport_code.upper()}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        metar_text = response.text.strip()

        if not metar_text or metar_text == "No errors" or "No METAR" in metar_text:
            return None

        return metar_text
    except requests.RequestException:
        return None

def decode_metar(metar_text):
    """Decode METAR into plain English"""
    if not metar_text:
        return None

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

    # Airport code (first part)
    if parts:
        decoded['airport'] = parts[0]

    # Time (format: DDHHMMz)
    time_match = re.search(r'(\d{6})Z', metar_text)
    if time_match:
        time_str = time_match.group(1)
        day = time_str[:2]
        hour = int(time_str[2:4])
        minute = time_str[4:6]

        # Calculate Israel time (UTC+2 or UTC+3 for DST)
        # Israel observes DST from late March to last Sunday of October
        now = datetime.now(timezone.utc)
        current_year = now.year

        # Find last Sunday of October for DST end
        # Last Sunday of October is when DST ends at 02:00
        last_day_of_october = 31
        last_sunday_october = last_day_of_october
        while datetime(current_year, 10, last_sunday_october).weekday() != 6:  # 6 = Sunday
            last_sunday_october -= 1

        # Find last Friday before April 2 for DST start (approximately late March)
        # DST starts on the Friday before the last Sunday of March at 02:00
        last_day_of_march = 31
        last_sunday_march = last_day_of_march
        while datetime(current_year, 3, last_sunday_march).weekday() != 6:  # 6 = Sunday
            last_sunday_march -= 1
        dst_start_day = last_sunday_march - 2  # Friday before last Sunday

        # Determine if we're in DST period
        dst_start = datetime(current_year, 3, dst_start_day, 2, 0, tzinfo=timezone.utc)
        dst_end = datetime(current_year, 10, last_sunday_october, 2, 0, tzinfo=timezone.utc)

        if dst_start <= now < dst_end:
            israel_offset = 3  # IDT (Israel Daylight Time, UTC+3)
            israel_tz = "IDT"
        else:
            israel_offset = 2  # IST (Israel Standard Time, UTC+2)
            israel_tz = "IST"

        israel_hour = (hour + israel_offset) % 24

        decoded['time'] = f"Observed on day {day} at {hour}:{minute} UTC ({israel_hour}:{minute} {israel_tz})"

    # Wind (format: DDDSSKT or DDDSSKKT where DDD=direction, SS(K)=speed)
    wind_match = re.search(r'(\d{3}|VRB)(\d{2,3})(G\d{2,3})?(KT|MPS)', metar_text)
    if wind_match:
        direction = wind_match.group(1)
        speed = wind_match.group(2)
        gust = wind_match.group(3)
        unit = wind_match.group(4)

        if direction == "VRB":
            wind_dir = "variable direction"
        elif direction == "000":
            wind_dir = "calm"
        else:
            # Convert direction to compass
            deg = int(direction)
            directions = ["North", "North-Northeast", "Northeast", "East-Northeast",
                         "East", "East-Southeast", "Southeast", "South-Southeast",
                         "South", "South-Southwest", "Southwest", "West-Southwest",
                         "West", "West-Northwest", "Northwest", "North-Northwest"]
            idx = round(deg / 22.5) % 16
            wind_dir = f"from the {directions[idx]}"

        speed_text = f"{int(speed)} {'knots' if unit == 'KT' else 'meters per second'}"

        if gust:
            gust_speed = gust[1:]  # Remove 'G'
            decoded['wind'] = f"Wind {wind_dir} at {speed_text}, gusting to {gust_speed} {'knots' if unit == 'KT' else 'meters per second'}"
        elif wind_dir == "calm":
            decoded['wind'] = "Wind is calm"
        else:
            decoded['wind'] = f"Wind {wind_dir} at {speed_text}"

    # Visibility (format: ####SM or ####)
    vis_match = re.search(r'(\d{1,2})SM|(\d{4})\s', metar_text)
    if vis_match:
        if vis_match.group(1):
            decoded['visibility'] = f"Visibility {vis_match.group(1)} statute miles"
        elif vis_match.group(2):
            vis_meters = int(vis_match.group(2))
            decoded['visibility'] = f"Visibility {vis_meters} meters"

    # Weather phenomena
    weather_codes = {
        'RA': 'rain', 'SN': 'snow', 'FG': 'fog', 'BR': 'mist',
        'HZ': 'haze', 'DZ': 'drizzle', 'TS': 'thunderstorm',
        'SH': 'showers', 'FZ': 'freezing', 'MI': 'shallow',
        'PR': 'partial', 'BC': 'patches', 'BL': 'blowing',
        'DR': 'drifting', '+': 'heavy', '-': 'light'
    }

    weather_items = []
    weather_pattern = r'(?:^|\s)([-+]?(?:MI|PR|BC|DR|BL|SH|TS|FZ)?(?:DZ|RA|SN|SG|IC|PL|GR|GS|UP|BR|FG|FU|VA|DU|SA|HZ|PY|PO|SQ|FC|SS|DS)+)(?:\s|$)'
    for match in re.finditer(weather_pattern, metar_text):
        wx = match.group(1)
        decoded_wx = []

        i = 0
        while i < len(wx):
            found = False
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

    # Sky condition
    sky_pattern = r'(SKC|CLR|FEW|SCT|BKN|OVC)(\d{3})?'
    sky_conditions = []
    for match in re.finditer(sky_pattern, metar_text):
        condition = match.group(1)
        height = match.group(2)

        sky_text = {
            'SKC': 'Sky clear',
            'CLR': 'Clear',
            'FEW': 'Few clouds',
            'SCT': 'Scattered clouds',
            'BKN': 'Broken clouds',
            'OVC': 'Overcast'
        }.get(condition, condition)

        if height:
            height_feet = int(height) * 100
            sky_conditions.append(f"{sky_text} at {height_feet} feet")
        else:
            sky_conditions.append(sky_text)

    if sky_conditions:
        decoded['sky_condition'] = ', '.join(sky_conditions)

    # Temperature and dewpoint (format: TT/DD or M=minus)
    temp_match = re.search(r'\s(M?\d{2})/(M?\d{2})\s', metar_text)
    if temp_match:
        temp = temp_match.group(1)
        dewpoint = temp_match.group(2)

        temp_c = int(temp.replace('M', '-'))
        temp_f = round(temp_c * 9/5 + 32)
        decoded['temperature'] = f"Temperature {temp_c}°C ({temp_f}°F)"

        dew_c = int(dewpoint.replace('M', '-'))
        dew_f = round(dew_c * 9/5 + 32)
        decoded['dewpoint'] = f"Dewpoint {dew_c}°C ({dew_f}°F)"

    # Altimeter (format: Axxxx)
    alt_match = re.search(r'A(\d{4})', metar_text)
    if alt_match:
        alt_value = alt_match.group(1)
        alt_inhg = f"{alt_value[:2]}.{alt_value[2:]}"
        decoded['altimeter'] = f"Altimeter {alt_inhg} inHg"

    return decoded

def create_summary(decoded):
    """Create a friendly plain English summary"""
    if not decoded:
        return None

    summary_parts = []

    # Sky condition
    if decoded['sky_condition']:
        summary_parts.append(decoded['sky_condition'])

    # Weather
    if decoded['weather']:
        summary_parts.append(decoded['weather'].replace('Weather: ', ''))

    # Temperature
    if decoded['temperature']:
        summary_parts.append(decoded['temperature'])

    # Wind
    if decoded['wind']:
        summary_parts.append(decoded['wind'])

    # Visibility
    if decoded['visibility']:
        summary_parts.append(decoded['visibility'])

    return '. '.join(summary_parts) + '.'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/metar', methods=['POST'])
def get_metar():
    airport_code = request.form.get('airport_code', '').strip().upper()

    if not airport_code:
        return render_template('index.html', error="Please enter an airport code")

    if len(airport_code) != 4:
        return render_template('index.html', error="Airport code should be 4 characters (e.g., KHIO)")

    metar_text = fetch_metar(airport_code)

    if not metar_text:
        return render_template('index.html', error=f"Could not fetch METAR for {airport_code}. Please check the airport code.")

    decoded = decode_metar(metar_text)
    summary = create_summary(decoded)

    return render_template('result.html',
                         airport_code=airport_code,
                         raw_metar=metar_text,
                         decoded=decoded,
                         summary=summary)

if __name__ == '__main__':
    app.run(debug=True)
