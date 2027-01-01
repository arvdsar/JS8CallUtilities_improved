'''
Created on 21 May 2019
JS8CallGPSUI Copyright 2019 M0IAX
@author: Mark Bumstead M0IAX
http://m0iax.com
'''

import json
from networkGPSListener import netWorkGPS

GPSD_HOST = '127.0.0.1'
GPSD_PORT = 2947


class GpsListener(netWorkGPS):
    """Reads JSON reports from gpsd.

    Talks to gpsd directly: the gps package on PyPI (3.19) does not work with
    Python 3.9 and later.
    """

    def __init__(self, precision, showoutput, host=GPSD_HOST, port=GPSD_PORT):
        super().__init__(host, port, precision, showoutput)

    def onConnect(self):
        self.sock.sendall(b'?WATCH={"enable":true,"json":true};\n')

    def processLine(self, rawLine):
        try:
            report = json.loads(rawLine)
        except ValueError:
            return
        if self.showOutput:
            print(report)
        if not isinstance(report, dict) or report.get('class') != 'TPV':
            return
        # mode 2 is a 2D fix, 3 is a 3D fix, lower means no fix
        if report.get('mode', 0) < 2 or 'lat' not in report or 'lon' not in report:
            self.clearFix()
            return
        self.setFix(report['lat'], report['lon'])
