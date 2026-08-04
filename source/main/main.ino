
// ----------------------------------------------------------------------------
// includes

#include <WiFi.h>
#include <WiFiUdp.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <ADS1115_lite.h>
#include <Preferences.h>

#include <cstdint>
#include <cstring>


// ----------------------------------------------------------------------------
// types, macros, and constants

enum Led : uint8_t
{
	yellow = 26,
	green  = 27,
};

struct Metrics
{
	uint16_t faults     ;
	double   current    ;
	double   voltage    ;
	double   temperature;
};

struct Sensors
{
	OneWire           temperatureBus;
	DallasTemperature temperature   ;
	ADS1115_lite      ads1115       ;
	Preferences       config        ;
};

#define ADS1115_SENSITIVITY ((double)0.0631)
#define ADS1115_OFFSET      ((double)2.5197)

#define WIFI_SSID "CVTM-NETWORK-NO-1"
#define WIFI_PASS "CVTM.N3TW0RK.N0.1!"

static const uint32_t SERIAL_NUMBER = 0x00000000;

enum State : uint32_t
{
	entry = 0,
	main,
};

enum PacketType : uint8_t
{
	ping        = 0,
	connect        ,
	req_metrics    ,
	get_metrics    ,
	req_color      ,
	get_color      ,
	set_color      ,
	reset_current  ,
};


// ----------------------------------------------------------------------------
// variables

static uint32_t startupTime;
static Metrics metrics;
static Sensors sensors;
static State state;
static WiFiUDP udp;
static WiFiClient tcp;
static IPAddress serverIP;


// ----------------------------------------------------------------------------
// functions declarations

void setup(void);

void loop(void);

static void reset(void);

static void initLogger(void);

static void logInfo(const char* message);

static void logWarn(const char* message);

static void logError(const char* message);

static void initLed(const Led led);

static void setLed(const Led led, const bool state);

static void initMetrics(void);

static void initSensors(void);

static double fetchADS1115Reading(const uint16_t mux);

static double computeADS1115SensitivityByTemperature(const double temperature);

static double computeCurrentOffset(void);

static void updateCurrentReading(void);

static void updateVoltageReading(void);

static void updateTemperatureReading(void);

static void reconnectToWifi(void);

static void initState(void);

static void checkAndHandleConnection(void);

static void processEntryState(void);

static void processMainState(void);

static void sendPingPacket(void);

static void sendConnectPacket(void);

static void sendGetMetricsPacket(void);

static void sendGetColorPacket(void);


// ----------------------------------------------------------------------------
// functions definitions

void setup(void)
{
	sensors.config.begin("config", false);
	initLogger();
	initLed(Led::yellow);
	initLed(Led::green);
	initMetrics();
	initSensors();
	initState();
}

void loop(void)
{
	checkAndHandleConnection();

	if (State::entry == state)
	{
		processEntryState();
	}
	else  // State::main == state
	{
		processMainState();
	}
}

static void reset(void)
{
	ESP.restart();
}

static void initLogger(void)
{
	Serial.begin(115200);
}

static void logInfo(const char* message)
{
	Serial.print("info: ");
	Serial.println(message);
}

static void logWarn(const char* message)
{
	Serial.print("warn: ");
	Serial.println(message);
}

static void logError(const char* message)
{
	Serial.print("error: ");
	Serial.println(message);
}

static void initLed(const Led led)
{
	pinMode((uint8_t)led, OUTPUT);
	setLed(led, false);
}

static void setLed(const Led led, const bool state)
{
	digitalWrite((uint8_t)led, state ? HIGH : LOW);
}

static void initMetrics(void)
{
	metrics.faults      = 0  ;
	metrics.current     = 0.0;
	metrics.voltage     = 0.0;
	metrics.temperature = 0.0;
}

static void initSensors(void)
{
	sensors.temperatureBus = OneWire(19);
	sensors.temperature    = DallasTemperature(&sensors.temperatureBus);
	sensors.temperature.begin();

	if (!sensors.ads1115.testConnection())
	{
		logError("failed to initialize ads1115.");
		reset();
	}

	sensors.ads1115.setGain(ADS1115_REG_CONFIG_PGA_6_144V);
	sensors.ads1115.setSampleRate(ADS1115_REG_CONFIG_DR_860SPS);

	if (!sensors.config.isKey("currentOffset"))
	{
		sensors.config.putDouble("currentOffset", 0.0);
	}
}

static double fetchADS1115Reading(const uint16_t mux)
{
	sensors.ads1115.setMux(mux);
	sensors.ads1115.triggerConversion();
	const int16_t adsReading = sensors.ads1115.getConversion();
	const double voltageReading = (((double)adsReading * 6.144) / (double)INT16_MAX);
	return voltageReading;
}

static double computeADS1115SensitivityByTemperature(const double temperature)
{
	static const double coefficientsTable[4][16] =
	{
		{ -5.57487104e-06, -5.57487104e-06,  6.87435522e-06, -2.92254982e-06,  1.81584406e-06, -2.34082644e-06,  4.54746168e-06, -2.84902030e-06, -3.15138048e-06,  7.45454221e-06, -4.66678836e-06,  1.21261122e-06, -1.83656524e-07,  5.22014875e-07, -3.90440297e-06, -3.90440297e-06, },
		{  1.47246131e-04, -2.00000000e-05, -1.87246131e-04,  1.89845252e-05, -6.86919694e-05, -1.42166475e-05, -8.44414406e-05,  5.19824099e-05, -3.34881991e-05, -1.28029613e-04,  9.56066528e-05, -4.43969979e-05, -8.01866128e-06, -1.35283570e-05,  2.13208925e-06, -1.15000000e-04, },
		{  3.58502579e-03,  4.85748710e-03,  2.78502579e-03,  1.10240973e-03,  6.05335288e-04, -2.23750881e-04, -1.21033176e-03, -1.53492207e-03, -1.34997996e-03, -2.96515809e-03, -3.28938769e-03, -2.77729114e-03, -3.30144773e-03, -3.51691792e-03, -3.63088059e-03, -4.75955970e-03, },
		{  9.09000000e-01,  9.54000000e-01,  9.95000000e-01,  1.01100000e+00,  1.02100000e+00,  1.02200000e+00,  1.01600000e+00,  1.00000000e+00,  9.87000000e-01,  9.67000000e-01,  9.32000000e-01,  9.04000000e-01,  8.73000000e-01,  8.39000000e-01,  8.03000000e-01,  7.63000000e-01, },
	};
	static const double coefficientsSteps[] =
	{
		-40, -30, -20, -10, 0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120,
	};
	#define coefficientsStepsCount (uint32_t)(sizeof(coefficientsSteps) / sizeof(coefficientsSteps[0]))

	uint32_t index = 0;
	for (; (index < coefficientsStepsCount - 1) && (temperature > coefficientsSteps[index + 1]); ++index);

	const double x0 = coefficientsSteps[index];
	const double a  = coefficientsTable[0][index];
	const double b  = coefficientsTable[1][index];
	const double c  = coefficientsTable[2][index];
	const double d  = coefficientsTable[3][index];

	const double dx = temperature - x0;
	return a * dx * dx * dx + b * dx * dx + c * dx + d;
}

static double computeCurrentOffset(void)
{
	const double reading = fetchADS1115Reading(ADS1115_REG_CONFIG_MUX_SINGLE_0);
	const double currentOffset = -reading + ADS1115_OFFSET;
	sensors.config.putDouble("currentOffset", currentOffset);
}

static void updateCurrentReading(void)
{
	const double reading = fetchADS1115Reading(ADS1115_REG_CONFIG_MUX_SINGLE_0);
	const double currentOffset = sensors.config.getDouble("currentOffset");
	const double sensitivity = computeADS1115SensitivityByTemperature(metrics.temperature);
	metrics.current = (((reading + currentOffset) - ADS1115_OFFSET) / ADS1115_SENSITIVITY) * sensitivity;
}

static void updateVoltageReading(void)
{
	const double voltageMaxValue = 30.0;
	const double reading = fetchADS1115Reading(ADS1115_REG_CONFIG_MUX_SINGLE_1);
	metrics.voltage = (reading * voltageMaxValue) / 6.144;
}

static void updateTemperatureReading(void)
{
	sensors.temperature.requestTemperatures();
	const double temperatureReading = (double)sensors.temperature.getTempCByIndex(0);

	if (temperatureReading != (double)DEVICE_DISCONNECTED_C)
	{
		metrics.temperature = temperatureReading;
	}
}

static void reconnectToWifi(void)
{
	WiFi.disconnect();
	WiFi.begin(WIFI_SSID, WIFI_PASS);

	logInfo("wifi set up...");
	logInfo("connecting...");

	const uint32_t maxReconnectionDuration = 10000;
	const uint32_t reconnectionDuration = millis();

	while (WiFi.status() != WL_CONNECTED)
	{
		if ((millis() - reconnectionDuration) > maxReconnectionDuration)
		{
			logInfo("could not connect to wifi...");
			reset();
		}
	}

	logInfo("connected to wifi...");
}

static void initState(void)
{
	WiFi.setSleep(false);
	state = State::entry;
	startupTime = millis();

	if (!sensors.config.isKey("color"))
	{
		static const uint8_t white[3] = { 0xFF, 0xFF, 0xFF, };
		sensors.config.putBytes("color", white, 3);
	}
}

static void checkAndHandleConnection(void)
{
	if (WiFi.status() != WL_CONNECTED)
	{
		logInfo("lost wifi connection, returning to entry state.");
		state = State::entry;
	}
}

static void processEntryState(void)
{
	setLed(Led::yellow, false);
	setLed(Led::green, false);
	reconnectToWifi();

	const IPAddress broadcastIP = "255.255.255.255";
	udp.beginPacket(broadcastIP, 25001);
	const char* entryString = "hello, cvtm meter would like to join the party.";
	udp.write((uint8_t*)entryString, strlen(entryString));
	udp.endPacket();

	Serial.print("info: broadcast sent (");
	Serial.print(broadcastIP);
	Serial.println("), waiting for response...");

	uint64_t startTime = millis();

	while ((millis() - startTime) < 5000)
	{
		int packetSize = udp.parsePacket();

		if (packetSize)
		{
			const char* expectedString = "welcome to the party!";

			char incomingPacket[255];
			int len = udp.read(incomingPacket, sizeof(incomingPacket) - 1);

			if (len >= strlen(expectedString))
			{
				incomingPacket[len] = '\0';
			}

			Serial.print("info: received response: ");
			Serial.println(incomingPacket);

			if (strcmp(incomingPacket, expectedString) == 0)
			{
				logInfo("correct response received, switching to main state...");
				state = State::main;
				serverIP = udp.remoteIP();
				return;
			}
		}
	}

	logWarn("no valid response received, retrying...");
}

static void processMainState(void)
{
	tcp.stop();
	tcp.setNoDelay(true);

	if (!tcp.connect(serverIP, 25002))
	{
		logError("failed to connect, returning to entry state.");
		state = State::entry;
		return;
	}

	logInfo("tcp connection established.");
	sendConnectPacket();
	uint32_t idlingTime = millis();

	while (tcp.connected())
	{
processMainState_begin:
		if ((millis() - idlingTime) > (5000 + 1000))
		{
			logWarn("tcp communication timeout reached.");
			tcp.clear();
			tcp.stop();
			break;
		}

		if (!tcp.available())
		{
			goto processMainState_begin;
		}
		const uint8_t syncByte = tcp.read();

		if (syncByte != 0x55)
		{
			goto processMainState_begin;
		}

		uint8_t serialNumberBytes[4] = {0};
		if (tcp.available() >= sizeof(serialNumberBytes))
		{
			for (uint8_t index = 0; index < sizeof(serialNumberBytes); ++index)
			{
				serialNumberBytes[index] = tcp.read();
			}
		}
		else
		{
			goto processMainState_begin;
		}
		const uint32_t serialNumber = ntohl(*((uint32_t*)serialNumberBytes));

		if (!tcp.available())
		{
			goto processMainState_begin;
		}
		const PacketType packetType = (PacketType)tcp.read();

		if (!tcp.available())
		{
			goto processMainState_begin;
		}
		const uint8_t payloadLength = tcp.read();

		uint8_t payload[255] = {0};
		for (uint8_t index = 0; (index < payloadLength) && tcp.available(); ++index)
		{
			payload[index] = tcp.read();
		}

		setLed(Led::yellow, true);

		if (memcmp(&SERIAL_NUMBER, &serialNumber, 4) != 0)
		{
			++(metrics.faults);
			goto processMainState_begin;
		}

		idlingTime = millis();

		switch (packetType)
		{
			case PacketType::req_metrics:
			{
				logInfo("received a req_metrics packet.");
				sendGetMetricsPacket();
			} break;

			case PacketType::req_color:
			{
				logInfo("received a req_color packet.");
				sendGetColorPacket();
			} break;

			case PacketType::set_color:
			{
				logInfo("received a set_color packet.");
				sensors.config.putBytes("color", payload, 3);
				sendPingPacket();
			} break;

			case PacketType::reset_current:
			{
				logInfo("received a reset_current packet.");
				computeCurrentOffset();
				sendPingPacket();
			} break;

			default:
			{
				logInfo("received an unknown packet.");
			} break;
		}

		setLed(Led::yellow, false);
	}

	logWarn("tcp connection lost, returning to entry state.");
	tcp.clear();
	tcp.stop();
	delay(3000);
	state = State::entry;
}

static void sendPingPacket(void)
{
	setLed(Led::green, true);

	uint8_t payload[7];
	payload[0] = 0x55;
	const uint32_t serialNumberInNetworkEndianess = htonl(SERIAL_NUMBER);
	(void)memcpy(payload + 1, &serialNumberInNetworkEndianess, 4);
	payload[5] = PacketType::ping;
	payload[6] = 0;

	tcp.write(payload, sizeof(payload));
	setLed(Led::green, false);
}

static void sendConnectPacket(void)
{
	setLed(Led::green, true);

	uint8_t payload[7];
	payload[0] = 0x55;
	const uint32_t serialNumberInNetworkEndianess = htonl(SERIAL_NUMBER);
	(void)memcpy(payload + 1, &serialNumberInNetworkEndianess, 4);
	payload[5] = PacketType::connect;
	payload[6] = 0;

	tcp.write(payload, sizeof(payload));
	setLed(Led::green, false);
}

static void sendGetMetricsPacket(void)
{
	setLed(Led::green, true);
	updateCurrentReading();
	updateVoltageReading();
	updateTemperatureReading();

	uint8_t payload[19];
	payload[0] = 0x55;
	const uint32_t serialNumberInNetworkEndianess = htonl(SERIAL_NUMBER);
	(void)memcpy(payload + 1, &serialNumberInNetworkEndianess, 4);
	payload[5] = PacketType::get_metrics;
	payload[6] = 12;

	const uint32_t uptime = millis() - startupTime;
	const uint32_t uptimeInNetworkEndianess = htonl(uptime);
	(void)memcpy(payload + 7, &uptimeInNetworkEndianess, 4);

	const uint16_t faultsInNetworkEndianess = htons(metrics.faults);
	(void)memcpy(payload + 11, &faultsInNetworkEndianess, 2);

	const int16_t currentInMilliAmperes = (int16_t)(metrics.current * 1000.0);
	const uint16_t current = htons(*((uint16_t*)&currentInMilliAmperes));
	(void)memcpy(payload + 13, &current, 2);

	const int16_t voltageInMilliVolts = (int16_t)(metrics.voltage * 1000.0);
	const uint16_t voltage = htons(*((uint16_t*)&voltageInMilliVolts));
	(void)memcpy(payload + 15, &voltage, 2);

	const int16_t temperatureInDeciCelsiuses = (int16_t)(metrics.temperature * 100.0);
	const uint16_t temperature = htons(*((uint16_t*)&temperatureInDeciCelsiuses));
	(void)memcpy(payload + 17, &temperature, 2);

	tcp.write(payload, sizeof(payload));
	setLed(Led::green, false);
}

static void sendGetColorPacket(void)
{
	setLed(Led::green, true);

	uint8_t payload[10];
	payload[0] = 0x55;
	const uint32_t serialNumberInNetworkEndianess = htonl(SERIAL_NUMBER);
	(void)memcpy(payload + 1, &serialNumberInNetworkEndianess, 4);
	payload[5] = PacketType::get_color;
	payload[6] = 3;

	sensors.config.getBytes("color", payload + 7, 3);
	tcp.write(payload, sizeof(payload));
	setLed(Led::green, false);
}


// ----------------------------------------------------------------------------
// safety checks
