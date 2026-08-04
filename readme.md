
<!--
  @file readme.md
  
  @copyright This file is a part of the "cvtm" project and is distributed, and
  licensed under "MIT" license.
  
  @author yorissu
  
  @date 2024-10-17
-->

<div id="cvtm" align="center">
	<a href="https://github.com/yorissu/cvtm"><img src="./logo.svg" alt="Logo" width="150"></a><br>
	<div>
		<img src="https://img.shields.io/badge/license-MIT-brightgreen.svg?style=flat-square" alt="license" />
		<img src="https://img.shields.io/badge/languages-c_&_c++_&_python3-brightgreen.svg?style=flat-square" alt="languages" />
		<img src="https://img.shields.io/badge/dev_board-esp32_wroom_32-blue.svg?style=flat-square" alt="dev-board" />
	</div>
	<h1>CVTM</h1>
	<b>Current, Voltage, and Temperature Meter</b><br>
	<a href="https://github.com/yorissucvtm/issues/new">Report a bug</a>
	·
	<a href="https://github.com/yorissu/cvtm/issues/new">Request a feature</a>
</div>

## Table of Contents
- [About the project](#about-the-project)
	- [Introductions](#introductions)
- [What is a CVTM Meter?](#what-is-a-cvtm-meter)
- [What is a CVTM Meter Emulator?](#what-is-a-cvtm-meter-emulator)
- [The CVTM Dashboard Overview](#the-cvtm-dashboard-overview)
	- [Dashboard Layout](#dashboard-layout)
- [Real-Time Monitoring](#real-time-monitoring)
	- [Metrics Displayed](#metrics-displayed)
	- [Statistical Widgets](#statistical-widgets)
	- [Alerts and Notifications](#alerts-and-notifications)
- [Meter Emulator Configuration](#meter-emulator-configuration)
	- [Setting Baseline Values](#setting-baseline-values)
	- [Noise Range Settings](#noise-range-settings)
- [Calibration of the Current Sensor](#calibration-of-the-current-sensor)
- [Dashboard Settings](#dashboard-settings)
- [Conclusion](#conclusion)
- [Getting started](#getting-started)
	- [Cloning the project](#cloning-the-project)
- [License](#license)

## Introductions
Welcome to the readme of the CVTM project! This document provides a description and an overview of the CVTM Meter, the CVTM Meter Emulator, the CVTM Dashboard, and how to interact with them and their various controls. The dashboard is designed to monitor and manage CVTM meters in real-time, offering insights into voltage, current, temperature, and other metrics. It allows users to configure thresholds, calibrate sensors, and monitor system performance.

Here is a sneaky peek:
![Sneaky Peek](./sneaky-peek.png)

## What is a CVTM Meter?
The CVTM Meter is a physical device designed to measure electrical parameters such as current, voltage, and temperature for DC (Direct Current) electrical systems. It is primarily designed for experimental and educational use, but could be adapted for residential and commercial systems as well. The CVTM meter provides valuable insights into the electrical system by measuring:
- `Current`. Ranges from 0.000A to 30.000A (both positive and negative).
- `Voltage`. Ranges from 0.000V to 30.000V.
- `Temperature`. Ranges from -20.00°C to 120.00°C.

The CVTM Meter also tracks two additional metrics:
- `Uptime`. The total running time of the meter.
- `Faults`. The number of faults the meter has encountered during operation.

## What is a CVTM Meter Emulator?
The CVTM Meter Emulator is a software tool that simulates the behavior of the actual CVTM Meter. It allows users to simulate different scenarios, such as varying current, voltage, or temperature readings, without needing the physical hardware. The emulator replicates not only the mechanics for measuring the metrics, but also communication, polling frequency, settings, configuration, and all other aspects of the CVTM Meter. This feature is particularly useful for testing and calibration purposes, and it includes settings for:
- `Baseline Values`. Set the baseline values for each metric (current, voltage, temperature).
- `Noise Ranges`. Add random noise ranges to the baseline values to simulate real-world fluctuations.

The emulator allows you to configure the device settings and test the dashboard interface without having the physical CVTM Meter connected.

## The CVTM Dashboard Overview
The CVTM Dashboard provides an intuitive graphical user interface for real-time monitoring and configuration of CVTM Meters. It displays live metrics, historical data, and allows you to configure and calibrate connected meters.

### Dashboard Layout
The dashboard is divided into two main panels:
- `Navigation Panel`. Located on the left.
- `Content Panel`. Located on the right.

The navigation panel allows to switch through the dashboards windows, which are:
- `Status`. Is dedicated for the graphs, statistics and other wayt to display the current state of the meters and metrics.
- `Configure`. Is dedicated to configure meters, meter emulators, and the dashboard itself.
- `Update`. Is dedicated for the updating of the meters firmware Not implemented yet.
- `Manual`. Is dedicated for the decsription of the project and it's components within the dashboard.

## Real-Time Monitoring
The CVTM Dashboard provides real-time monitoring of connected meters. It allows you to observe the metrics of each meter and receive alerts when values exceed or fall below specified thresholds.

### Metrics Displayed
- `Current`. Measured in amperes (A), this shows the flow of electricity through the system.
- `Voltage`. Measured in volts (V), this indicates the electrical potential difference.
- `Temperature`. Measured in degrees Celsius (°C), this displays the temperature of the meter or system.
- `Power`. A derived metric (Voltage * Current), providing the power consumption of the system.
- `Uptime`. Shows the duration for which the meter has been active.
- `Faults`. Indicates the number of faults detected by the meter.

### Statistical Widgets
- `Min`. Displays the minimum value recorded during the monitoring period.
- `Max`. Displays the maximum value recorded.
- `Avg`. Shows the average value over time.
- `Std Dev`. Displays the standard deviation, providing insight into how much fluctuation is present in the data.

### Alerts and Notifications
The dashboard allows you to set thresholds for each metric (current, voltage, temperature, etc.). If any metric exceeds or falls below the specified threshold, the dashboard will trigger visual alerts, which include:
- `Visual pop-ups`. Alerts appear on the dashboard indicating that a threshold has been crossed.
- `Alert Colors`. Colors in the alert pop ups indicate the meter it originated from and the severity of the alert.

## Meter Emulator Configuration
The CVTM Meter Emulator allows you to simulate the operation of the CVTM Meter within the dashboard. This is useful for testing, calibration, and troubleshooting.

### Setting Baseline Values
The emulator allows you to configure the baseline values for each metric:
- `Current`. Set the base value for the current measurement.
- `Voltage`. Set the base value for the voltage measurement.
- `Temperature`. Set the base value for the temperature.

### Noise Range Settings
The emulator can simulate real-world fluctuations by adding random noise to the baseline values. You can set the noise ranges for:
- `Current`. Set the range of random fluctuation that can be added to the baseline current.
- `Voltage`. Set the range of fluctuation for the voltage.
- `Temperature`. Set the range for temperature fluctuations.

This ensures that the emulator behaves realistically, allowing you to observe how the dashboard responds to varying data.

## Calibration of the Current Sensor
The CVTM Meter requires calibration to ensure that the current sensor is reading zero when no current is flowing through the system.
How to Calibrate
- `Ensure no current flow`. Disconnect any active loads or devices that could be drawing current.
- `Reset Current`. The dashboard sends a reset current command which makes the meter compute compute and store a new current offset internally.

## Dashboard Settings
The dashboard has several key settings that allow you to configure the polling and data sampling for each connected CVTM Meter.
- `Poll Rate`. It determines how often the dashboard queries the meters for updates. The default rate is every 500 milliseconds, but you can adjust this to a higher or lower interval in the range of 300ms-2000ms.
- `Sampling Capacity`. It controls how much data is stored for historical analysis. It determines how many data points are retained for calculating statistics and generating graphs. You can configure this setting based on your system's available memory and your desired level of detail.

## Conclusion
The CVTM Dashboard is a powerful tool for monitoring and managing electrical systems in real time. Whether you're using it to monitor home energy usage or for larger commercial systems, the dashboard provides a detailed overview of your system's performance. With features like threshold alerts, real-time graphs, and meter emulator settings, you have full control over the system's metrics and can easily identify any issues or inefficiencies in your electrical setup.

## Getting started
This section provides instructions to work on the project locally.

### Cloning the project
Follow these steps to clone the project:
```sh
git clone https://github.com/yorissu/cvtm.git <project-root>
cd <project-root>
```

<div align="right">
	<a href="#cvtm">(to the top)</a>
</div>

## License
The cvtm project is released under the **MIT** license. Users and contributors are required to review and comply with the license terms specified in the [license.md file](./license.md). The license outlines the permitted usage, distribution, and intellectual property rights associated with the cvtm project.

Please refer to the [license.md file](./license.md) for more details. By using, modifying, or distributing the cvtm project, you agree to be bound by the terms and conditions of the license.

<div align="right">
	<a href="#cvtm">(to the top)</a>
</div>
