#PIP install pyserial
#PIP install maidenhead
# 
 
import threading
import configparser
import time
import serial
import maidenhead as mh
import os
import platform
import sys
import traceback
import settings
from nmea import FixTracker
#from OSGridConverter import latlong2grid 

platform_windows='Windows'
platform_linux='Linux'

configfilename=sys.path[0]+"/gps.cfg"

readGPS=True
class GPSListener(FixTracker, threading.Thread):
    def __init__(self, comportName, comportSpeed, precision, showoutput):
        threading.Thread.__init__(self)
        self.readGPS=False
        self.gps=None
        self.clearFix()
        try:
            
            self.status="GPS Running"
           
            self.location_precision=int(precision)

            self.comPort = comportName
            
            self.comPortSpeed = comportSpeed

            self.showOutput=showoutput
            #set COM3 for testing. the config should have loaded 
            #and the correct com port sent in which will be set later.
        
            print('Location Precision is %s' % (self.location_precision,))
            print('Initializing GPS on '+self.comPort+'. Com port speed='+self.comPortSpeed+'. Please wait....')
            
            self.current_ngr = None
            self.current_epoch = None
            self.altitude = None
            self.mh_grid = None

            #comportspeed=self.getComPortSpeed()
            
            self.gps = serial.Serial(self.comPort,self.comPortSpeed,timeout=1)
            #self.gps = Serial(port=self.comPort, baudrate=self.comPortSpeed)
            
            
            self.readGPS=True
        except:
            print("I'm having a problem getting data from your GPS, error message below:")
            traceback.print_exc()
            self.setStatus("Error initilizing GPS, check com port and restart this app.")
    def setStatus(self, statusString):
        self.status=statusString  
    def getStatus(self):
        return self.status
    def setPrecision(self, precision):
        self.location_precision = precision
    def getAltitude(self):
        return self.altitude
    def getCurrentLat(self):
        return self.current_lat
    def getCurrentLon(self):
        return self.current_lon
    def get_current_latlon(self):
        self.current_latlon = str(self.current_lat)+" "+str(self.current_lon)
        return self.current_latlon
    def get_current_epoch(self):
        return self.current_epoch
    def get_ngr(self):
        return ""
        #return self.current_ngr
    def setReadGPS(self, read):
        self.readGPS = read
    def setShowDebug(self, show):
        self.showOutput=show
        
    def run(self):
        buffer = b''
        try:
            while self.readGPS:
                # readline returns what it has after the timeout, possibly half a line
                buffer += self.gps.readline()
                if buffer.endswith(b'\n'):
                    self.processLine(buffer)
                    buffer = b''
        except (serial.SerialException, OSError, TypeError) as e:
            # TypeError: pyserial raises this when the port vanishes during a read
            print('GPS connection lost:', e)
            self.setStatus("Error, GPS connection lost. Check cable, then Save in Settings.")
            self.clearFix()
        finally:
            if self.gps!=None:
                self.gps.close()

#no longer support running standalone. may re-implement later
#if __name__ == "__main__":
#    try:
#        gpsl = GPSListener()
#        gpsl.start()    
#        #gpsl.setReadGPS(False)
#    except (KeyboardInterrupt, SystemExit):
#        gpsl.setReadGPS(False)
#        print("Done.\nClosing GPS Listener.")

