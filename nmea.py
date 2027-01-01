"""NMEA parsing and fix bookkeeping shared by the serial and network GPS listeners."""
import time
import maidenhead as mh

# A position older than this is not reported any more (GPS unplugged or silent)
FIX_MAX_AGE = 30


def checksumOK(line):
    """True if the sentence has no checksum, or a correct one."""
    body, star, checksum = line.strip().lstrip('$').partition('*')
    if not star:
        return True
    value = 0
    for char in body:
        value ^= ord(char)
    try:
        return value == int(checksum, 16)
    except ValueError:
        return False


def toDegrees(value, hemisphere):
    """Convert NMEA (d)ddmm.mmmm to signed decimal degrees."""
    number = float(value)
    degrees = int(number/100)
    result = degrees+(number-degrees*100)/60
    return -result if hemisphere in ('S', 'W') else result


class FixTracker:
    """Mixin that keeps the current position, and drops it when the fix is lost."""

    def clearFix(self):
        self.mhGrid = None
        self.current_lat = None
        self.current_lon = None
        self.fixTime = None

    def setFix(self, lat, lon):
        self.mhGrid = mh.to_maiden(lat, lon, precision=self.location_precision)
        self.current_lat = lat
        self.current_lon = lon
        self.fixTime = time.monotonic()

    def getMaidenhead(self):
        if self.fixTime is not None and time.monotonic()-self.fixTime > FIX_MAX_AGE:
            self.clearFix()
        return self.mhGrid

    def processLine(self, rawLine):
        """Handle one raw NMEA line. Damaged or irrelevant lines are ignored."""
        line = rawLine.decode('ascii', errors='replace').strip()
        if self.showOutput:
            print(line)
        fields = line.split(',')
        # $GPRMC, $GNRMC, ... : the talker id depends on the satellite system used
        if not (len(fields[0]) == 6 and fields[0][0] == '$' and fields[0].endswith('RMC')):
            return
        if len(fields) < 7 or not checksumOK(line):
            return
        if fields[2] != 'A':
            self.clearFix()
            return
        try:
            lat = toDegrees(fields[3], fields[4])
            lon = toDegrees(fields[5], fields[6])
        except ValueError:
            return
        self.setFix(lat, lon)
