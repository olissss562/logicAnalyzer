- [How to install](#how-to-install)
- [First run](#first-run)
- [Usage](#usage)
  - [Arguments](#arguments)
    - [Positional arguments](#positional-arguments)
    - [Optional](#optional)
  - [Configuration file rules](#configuration-file-rules)
    - [Head settings](#head-settings)
    - [Stage settings](#stage-settings)
    - [Trimmer stage settings](#trimmer-stage-settings)
    - [Trimmer and Multiple recordings channel settings](#trimmer-and-multiple-recordings-channel-settings)
    - [Channel settings](#channel-settings)
    - [Threshold Logic](#threshold-logic)
    - [Example Configuration](#example-configuration)
  - [Notes](#notes)


# How to install
 - 1 You must have python 3.13 installed https://www.python.org/downloads/ (not tested on any other version)
 - 2 Pull the repository `git pull git@192.168.3.86:psi-projects/logic-analyzer.git`
 - 3 Install python libraries `pip install -r requirements.txt`
```
cd ~
git pull git@192.168.3.86:psi-projects/logic-analyzer.git
python3 -m .venv -venv
. ./.venv/Scripts/activate 
pip install -r requirements.txt
```

# First run
Simple running of the script will take you through setting up script configuration file.
`python measure-PSI.py -st`

# Usage
It is recomended to run the srcript always in virtual enviroment(venv) and always have logic app running, it will start on windows, but on linux might be a problem
`. ./.venv/Scripts/ativate` or for linux ` . ./.venv/bin/activate.sh`

options
 - `python measure-PSI.py [number of measurment]`
 - `python measure-PSI.py [number of measurment] [argument]`
 - `python measure-PSI.py [argument]`

USEFUL
 - `python measure-PSI.py [number of measurment] -s [stage number or name]`

    This will measure just the stage you want

 - `python measure-PSI.py --help` 

    This will show which arguments are available

The rest of the script very intuitive and will tell you what to do.

## Arguments
### Positional arguments
1. serial_number ~ `python measure-PSI.py [serial_number]`

Should be serial number of the PCB you are measuring

### Optional
1. -h / --help ~ `python measure-PSI.py --help`

    Shows help message

2. -csc / --change-script-configuration ~ `python measure-PSI.py [serial_number] --change-script-configuration`

    Change which script configuration will be used. Use in case you use many analyzers, output paths or analyzis configurations. Don't use if not needed, might make a mess in files.

3. -st / --start-up ~ `python measure-PSI.py [serial_number] --start-up`

    Repaires starting of script. Use when you want to start using different configuration file.

4. -o / --output ~ `python measure-PSI.py [serial_number] --output OUTPUT`

    Output will be saved here, but just one time.

5. -co / --change-output ~ `python measure-PSI.py [serial_number] --change-output`

    Changes default output directory.

6. -cc / --change-config ~ `python measure-PSI.py [serial_number] --change-config`

    Changes default configuration file.

7. -cn / --change-config-name ~ `python measure-PSI.py [serial_number] --change-config-name CHANGE_CONFIG_NAME`

    Changes configuration file name.

8. -id / --device-id-change ~ `python measure-PSI.py [serial_number] --device-id-change`

    Change device id.

9. -n / --config-name ~ `python measure-PSI.py [serial_number] --config-name`

    Show saleae measuring tool configuration file name.

10. -c / --config ~ `python measure-PSI.py [serial_number] --config CONFIG`

    Loads measuring form this config, but only for this measuring, otherwise default is used. Use -cc to change permanently.

11. -s / --stage ~ `python measure-PSI.py [serial_number] --stage STAGE`

    Run single stage. Use either index of the stage or stage name.



## Configuration file rules

The configuration file is a **JSON** document that defines the measurement process. It dictates how the Logic Analyzer interacts with the device, which channels to record, and what thresholds to validate.

### Head settings
The root of the JSON file contains the general device identifiers.

| Key | Type | Description |
| :--- | :--- | :--- |
| `device_name` | String | A name for the device being tested (e.g., `"Photobioreactor"`). |
| `config_name` | String | A unique identifier for this specific configuration setup (e.g., `"PSI25309"`). |
| `stages` | Array | A list of stage objects. Each object represents a distinct step in the measurement process. |

### Stage settings
Each item within the `stages` list represents a specific measurement task.

| Key | Type | Description |
| :--- | :--- | :--- |
| `name` | String | Unique name of the stage (e.g., `"ADC0(PIN Detector)"`). Used to identify the stage in logs and via the `--stage` argument. |
| `analyzer_type` | String | Defines the analysis logic. Types: `"multiple_recordings"`, `"basic"`. |
| `duration` | Number | Duration of the recording in seconds. |
| `sample_rate` | Number | Sampling rate in Hz. There are predefined values that can be used|
| `channels` | Array | List of channels defining inputs to record. |

Valid samplerates MHz
 - 50000000
 - 12500000
 - 6250000
 - 3125000
 - 1562500
 - 781250
 - 31250
 - 15625
 - 6250
 - 1250
 - 250
 - 50

### Trimmer stage settings

| Key | Type | Description |
| :--- | :--- | :--- |
| `name` | String | Name of the stage.|
| `analyzer_type` | String | In this case `trimmer`.|
| `sample_rate` | Number | Sampling rate in Hz. There are predefined values that can be used|
| `channels` | Array | List of channels defining inputs to record. |

### Trimmer and Multiple recordings channel settings
| Key | Type | Description |
| :--- | :--- | :--- |
| `name` | String | Label for the signal. |
| `analog_index` | Integer | The physical analog input index on the Logic Analyzer hardware. | 


### Channel settings 
Each item within the `channels` defines measured channel.

| Key | Type | Description |
| :--- | :--- | :--- |
| `name` | String | Label for the signal (e.g., `"J12_+5V"`). |
| `analog_index` | Integer | The physical analog input index on the Logic Analyzer hardware (0-based). |
| `noise_bound` | Float/Null | Maximum allowable noise amplitude. Use `null` to disable noise checks. |
| `threshold` | Array | Array of two values `[min, max]` defining valid voltage range. |

### Threshold Logic
The `threshold` array validates the signal voltage.
* **Range Check:** `[3.2, 3.4]` — Signal must be between 3.2V and 3.4V.
* **Max Only:** `[null, 5]` — Signal must be less than 5V.
* **Min Only:** `[3.3, null]` — Signal must be greater than 3.3V.
* **No Check:** `[null, null]` — Voltage level is not validated.


### Example Configuration

```json
{
  "device_name": "Photobioreactor",
  "config_name": "PSI25309",
  "stages": [
    {
      "name": "test",
      "analyzer_type": "basic",
      "duration": 2,
      "sample_rate": 781250,
      "channels": [
        {
          "name": "CH1",
          "analog_index": 0,
          "noise_bound": 0.1,
          "threshold": [4.9, 5.1]
        }
      ]
    }
  ]
}

```

## Notes

If you are on linux, dont forget to edit virtual enviroment starting script. Just add these two lines to the start of venv script:

set -gx GRPC_VERBOSITY ERROR

set -gx GLOG_minloglevel 2

> This is for fish shell. Not needed for Windows.
