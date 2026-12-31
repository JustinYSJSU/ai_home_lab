import time
import smbus2
import bme280

# BME280 sensor address (default address)
address = 0x76

# Initialize I2C bus
bus = smbus2.SMBus(1)

# Load calibration parameters
calibration_params = bme280.load_calibration_params(bus, address)

def celsius_to_fahrenheit(celsius):
    """Helper function to convert given degrees to fahrenheit

    Args:
        celsius: The given temperature in celcius
    Returns:
        celcius temperature converted to fahrenheit
    """
    return (celsius * 9/5) + 32

def sensor_read_and_publish(bus, address, calibration_params):
    """Reads sensor data from the BME280, and publishes metrics

    Args:
        address: The address where the BME 280 sensor resides (0x76 by default)
        bus: The communication bus used (smbus2)
        calibration_params: default calibration paramteers for BME 280
    
    Returns:
        dict containing tempeature (F), pressure, and humidity from the BME 280
    """
    # Read sensor data
    data = bme280.sample(bus, address, calibration_params)
    # Extract temperature, pressure, and humidity
    temperature_celsius = data.temperature
    pressure = data.pressure
    humidity = data.humidity

    # Convert temperature to Fahrenheit
    temperature_fahrenheit = celsius_to_fahrenheit(temperature_celsius)
        
    print("Temperature: {:.2f} °C, {:.2f} °F".format(temperature_celsius, temperature_fahrenheit))
    print("Pressure: {:.2f} hPa".format(pressure))
    print("Humidity: {:.2f} %".format(humidity))
    return({
        "temp": temperature_fahrenheit,
        "pressure": pressure,
        "humidity": humidity
    })

def main():
    while True:
        try:
            sensor_read_and_publish(bus=bus, address=address, calibration_params=calibration_params)
            time.sleep(2)
        except KeyboardInterrupt:
            print('Program stopped')
            break
        except Exception as e:
            print('An unexpected error occurred:', str(e))
            break

if __name__ == "__main__":
    main()