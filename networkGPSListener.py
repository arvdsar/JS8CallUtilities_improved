import threading
from socket import create_connection
import time
import configparser
import os
import traceback
from nmea import FixTracker

PACKET_SIZE=256

class netWorkGPS(FixTracker, threading.Thread):
    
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
    def teminate(self):
        self.readGPS=False
    def setShowDebug(self, show):
        self.showOutput=show

    def __init__(self, serverip, serverport, precision, showoutput):
        threading.Thread.__init__(self)
        self.readGPS=True
        self.sock=None
        self.clearFix()
        try:
            self.status="GPS Running"
            self.location_precision=int(precision)
    
            self.showOutput = showoutput
            self.showLogOutput = False
            self.first = False
            self.listen = (serverip, int(serverport))

            self.current_ngr = None
            self.current_epoch = None
            self.altitude = None
        except:
            print("I'm having a problem getting data from your GPS, error message below:")
            traceback.print_exc()
            self.setStatus("Error initilizing GPS, check com port and restart this app.")
    def onConnect(self):
        pass
    def run(self):
        print('listening on', ':'.join(map(str, self.listen)))
        buffer = b''
        try:
            self.sock = create_connection(self.listen, timeout=5)
            self.onConnect()
            self.sock.settimeout(1)
            while self.readGPS:
                try:
                    data = self.sock.recv(PACKET_SIZE)
                except TimeoutError:
                    continue
                if not data:
                    raise ConnectionError('closed by the GPS server')
                # a sentence can be split over two packets, keep the unfinished part
                *lines, buffer = (buffer+data).split(b'\n')
                for line in lines:
                    self.processLine(line)
        except OSError as e:
            print('GPS connection lost:', e)
            self.setStatus("Error, no network GPS connection. Check it, then Save in Settings.")
            self.clearFix()
        finally:
            if self.sock!=None:
                self.sock.close()
            
if __name__ == "__main__":
    serverip = '192.168.1.105'
    serverport=10110
    #serverport=8080
    precision=6
    
    gps=netWorkGPS(serverip, serverport,precision, True)
    gps.start()
                
      
    
