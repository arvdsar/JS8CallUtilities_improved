# JS8Call Utilities (improved)

This is my improved version of **JS8CallUtilities_V2**, made with the help of [Claude](https://claude.com/claude-code).

## Credits

The original application was written by **Mark, M0IAX**. All credit for the idea and the functionality goes to Mark:

- Original project: https://github.com/m0iax/JS8CallUtilities_V2
- Contact: http://m0iax.com/findme

JS8Call was created by Jordan, KN4CRD: http://js8call.com

## What is different in this version

- Restyled user interface: tabs for GPS, APRS Message and Settings, aligned layout and higher contrast.
- Bug fixes:
  - The window no longer freezes when JS8Call does not answer; you get an error message instead.
  - Serial GPS receivers that send `$GNRMC` sentences work, and damaged data no longer stops the GPS.
  - GPSD works with Python 3.9 and later. The `gps` package is no longer needed.
  - Old or missing positions are never sent when the GPS fix is lost.
  - Saving settings no longer clears fields, and new GPS and port settings work without a restart.
- Instructions for installing in a Python virtual environment.
- Notes on the JS8Call settings needed to make the utilities work.

## Tested with

JS8Call 3.0.3 on macOS 27, using Python 3.14. The changes in this version have not been tested on Windows, Linux or Raspberry Pi.

## Installation in a virtual environment

Get the code:

    git clone https://github.com/arvdsar/JS8CallUtilities_improved.git
    cd JS8CallUtilities_improved

### macOS

With Homebrew Python, Tkinter is a separate package. Use the version that matches your Python:

    brew install python-tk@3.14

Create the virtual environment and install the dependencies:

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt

Start the application:

    .venv/bin/python JS8CallUtils_v2.py

### Linux and Raspberry Pi

Same as macOS, but install Tkinter and venv support with your package manager, for example `sudo apt install python3-tk python3-venv`.

### Windows

    py -m venv .venv
    .venv\Scripts\pip install -r requirements.txt
    .venv\Scripts\python JS8CallUtils_v2.py

Settings are saved to `utils.cfg` in the application folder.

## JS8Call settings

By default JS8Call ignores requests from other programs, and the utilities will not show an error when that happens.

In JS8Call open **Settings > Reporting**, and in the API section:

1. Enable the **UDP Server API**.
2. Enable **Accept UDP Requests**.
3. Use server `127.0.0.1` and port `2242` (the same values as in the utilities).

After clicking a button in the utilities it can take up to 15 seconds before anything happens, because the utilities wait for the next message from JS8Call.

### Transmitting

**TX With JS8Call** only transmits when:

- the outgoing message box in JS8Call is empty, and
- **AUTO** is enabled in JS8Call.

Otherwise the message waits in the JS8Call queue and **can be transmitted later**, for example after you clear the message box. Restart JS8Call to empty the queue.

## Original documentation

The text below is from the original README by M0IAX.

JS8CallUtils_v2

<b>Note to existing users or users that already have python installed</b>
ensure you have the latest maidenhead python code using the command<br>
<b>pip install --upgrade maidenhead</b>
<br>
maidenhead 1.5.0 had chnaged the call to convert lat,lon to maidenhead so if you see and error then please ensure you update.
<br>

<b>NOTE</b>
In order to use SOTA Spot Option for APRS you need to register. Please see https://www.sotaspots.co.uk/Aprs2Sota_Info.php for more details
<br>

This project is designed for use with JS8Call by Jordan KN4CRD - http://js8call.com

GPS Functions in this version will work on a Windows, Linux (Including Raspberry Pi) and Mac OS computer.

If you have a GPS connected to your computer it will allow you to send your maidenhead grid to JS8Call to set its locator and/or to transmit to @APRSIS<br>
For raspberry pi please ensure you have installed and configured the GPSD service, searial connection does not currently work on the Pi.. I will investigate and fix that in future releases.

It also allows you to send messages into the ARRS system, APRS, Email or SMS message types.

When running click on settings and select the GPS Interface type. On Windows select coim port, on Raspberry Pi select GPSD and on Linux
select either GPSD or com port. Select 'None' if you do not have a GPS attached.
<br>
Enter the correct name for the com port that your GPS is using. on windows this will be something like 'COM4' (the number after COM on your system 
will probably be different)
on Linux it will be something like /dev/ttyAMA0 for example.
<br>
Set the other options you want (the default ones work nicely) and click Save. 
If you have configured the GPS correctly you should now be able to use the GPS functions on the GPS page (note it may take a few seconds on 
some systems to start the GPS and get a fix)
<br>
The APRS functions should be self explanatory. But if you need help please let me know.
<br>
The new networkGPS option has been tested with the Andoid App "GPS Tether". It may work with other NMEA output apps/devices. Please report any problems and I will address them as soon as I can.
<br>
You can find my social media contact info here: http:m0iax.com/findme

73!

Mark
