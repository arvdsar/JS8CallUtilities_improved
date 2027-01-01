from socket import socket, AF_INET, SOCK_DGRAM
import json
import time

TYPE_STATION_SETGRID='STATION.SET_GRID'
TYPE_TX_GRID='TX.SEND_MESSAGE'
TYPE_TX_SETMESSAGE='TX.SET_TEXT'
TYPE_TX_SEND='TX.SEND_MESSAGE'
TYPE_GET_CALL_ACTIVITY="RX.GET_CALL_ACTIVITY"
TYPE_WINDOWRAISE='WINDOW.RAISE'
TXT_ALLCALLGRID='@APRSIS GRID '
TXT_APRSIS='@APRSIS'
TYPE_STATION_GETCALLSIGN='STATION.GET_CALLSIGN'
# JS8Call sends a PING every 15 seconds, so waiting longer makes no sense
REPLY_TIMEOUT=20
MSG_ERROR='ERROR'
MSG_INFO='INFO'
MSG_WARN='WARN'

class js8CallUDPAPICalls:
    def __init__(self, serverip, serverport):
        self.listen = (serverip, serverport)

    def sendMessages(self, messages):
        """Wait for JS8Call to report in, then send it the (type, text) messages.

        Blocks for up to REPLY_TIMEOUT seconds, so do not call it from the UI
        thread. Raises OSError (TimeoutError included) when it does not work.
        """
        with socket(AF_INET, SOCK_DGRAM) as sock:
            sock.settimeout(REPLY_TIMEOUT)
            sock.bind(self.listen)
            content, addr = sock.recvfrom(65500)
            for messageType, messageText in messages:
                message = self.to_message(messageType, messageText, {'_ID': int(time.time()*1000)})
                print('sending outgoing message:', message)
                sock.sendto(message.encode(), addr)

    def to_message(self,typ, value='', params=None):
        if params is None:
            params = {}
        return json.dumps({'type': typ, 'value': value, 'params': params})
