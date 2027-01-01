#!/usr/bin/env python3

from tkinter import *
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from tkinter import IntVar, messagebox

import gpsdGPSListener
import serialGPSlistener
import networkGPSListener
import webbrowser
import settings
import js8callAPIsupport
import platform
import windowsLocation

gpsOption=""

MSG_ERROR='ERROR'
MSG_INFO='INFO'
MSG_WARN='WARN'

NAV_BUTTON_WIDTH=14
NAV_BUTTON_FONT = ('TkDefaultFont', 12)

SETTINGS_LABEL_FONT_SIZE=12

# Colours: grey window, white fields and buttons, dark hint text
BG_COLOUR='#c8c8c8'
FIELD_COLOUR='#ffffff'
TEXT_COLOUR='#000000'
HINT_COLOUR='#333333'
BORDER_COLOUR='#6e6e6e'
DISABLED_BG='#dddddd'
DISABLED_FG='#6a6a6a'

def applyStyle(root):
    # the native macOS theme ignores most colour settings, clam honours them
    style = ttk.Style(root)
    style.theme_use('clam')
    root.configure(background=BG_COLOUR)
    style.configure('.', background=BG_COLOUR, foreground=TEXT_COLOUR,
                    fieldbackground=FIELD_COLOUR, bordercolor=BORDER_COLOUR,
                    lightcolor=BG_COLOUR, darkcolor=BG_COLOUR)
    style.map('.', foreground=[('disabled', DISABLED_FG)])
    style.configure('TButton', background=FIELD_COLOUR, lightcolor=FIELD_COLOUR,
                    darkcolor=FIELD_COLOUR, padding=(10, 5))
    style.map('TButton', background=[('disabled', DISABLED_BG), ('pressed', '#b0c8e8'), ('active', '#e6eefa')],
              lightcolor=[('disabled', DISABLED_BG)], darkcolor=[('disabled', DISABLED_BG)])
    for name in ('TEntry', 'TCombobox'):
        style.configure(name, padding=4, lightcolor=FIELD_COLOUR)
        style.map(name, fieldbackground=[('disabled', DISABLED_BG), ('readonly', FIELD_COLOUR)],
                  foreground=[('disabled', DISABLED_FG)])
    style.configure('TNotebook.Tab', padding=(16, 5), background='#aaaaaa')
    style.map('TNotebook.Tab', background=[('selected', BG_COLOUR)], lightcolor=[('selected', BG_COLOUR)])

def callback(url):
    webbrowser.open_new(url)


class SettingsPage(ttk.Frame):
    def saveSettingsToFile(self, controller):
        
        print('AUTO ON START '+self.autoonstartcombo.get())
        yesno = self.autoonstartcombo.get()
        autoOnAtStart = 1
        if yesno=='No':
            autoOnAtStart=0
      
#        print('Auto On Start Option '+self.autodefaultcombo.get())
#        val = self.autoonstartcombo.get()
#        autoOption = 0
#        if val=='Auto TX Grid':
#            autoOption=1
 
        print('Default Auto Option '+self.autodefaultcombo.get())
        val = self.autodefaultcombo.get()
        autoOption = 0
        if val=='Auto TX Grid to APRSIS':
            autoOption=1
        if val=='Auto TX Grid to APRSIS and Update JS8Call Grid':
            autoOption=2
      
#      self.autodefaultcombo['values']= ("Auto update JS8Call Grid", "Auto TX Grid to APRSIS")
        print('Debug '+self.showdebugcombo.get())
        yesno = self.showdebugcombo.get()
        debug = 0
        if yesno=='Yes':
            debug=1
      
        settings.Settings().saveConfigFile(self.serverEntry.get(),
                                           self.serverPortEntry.get(),
                                           self.autotimeEntry.get(),
                                           autoOnAtStart,
                                           autoOption,
                                           self.maidPrecisionEntry.get(),
                                           self.comportEntry.get(),
                                           self.comportspeedEntry.get(),
                                           self.gpstypecombo.get(),
                                           debug)
        
        controller.refreshSettings()
        
        return 1
    
    def addY(self, y):
        return y+0.065
    
    def comchange(self,event):
        if self.gpstypecombo.get()=="com port":
            self.comportEntry.configure(state='normal')
            self.comportspeedEntry.configure(state='normal')
            self.comportspeedLabel.configure(text="GPS COM Port Speed")
            self.comportLabel.configure(text="GPS COM Port")
            
    
        elif self.gpstypecombo.get()=="Network":
            self.comportEntry.configure(state='normal')
            self.comportspeedEntry.configure(state='normal')
            self.comportspeedLabel.configure(text="GPS TCP Port")
            self.comportLabel.configure(text="GPS IP Address")
        
        elif self.gpstypecombo.get()=="Manual":
            self.comportEntry.configure(state='normal')
            self.comportspeedEntry.configure(state='disabled')
            self.comportspeedLabel.configure(text="GPS TCP Port")
            self.comportLabel.configure(text="Maidenhead Locator")
            
        else:
            self.comportEntry.configure(state='disabled')
            self.comportspeedEntry.configure(state='disabled')
            
         
    def __init__(self, parent, controller):
        ttk.Frame.__init__(self, parent, padding=16)
        self.columnconfigure(1, weight=1)
       
        self.controller = controller

        
                
        serverLabel = ttk.Label(self, text="JS8Call Server IP")
        serverLabel.grid(row=0, column=0, sticky='e', padx=(0, 10), pady=4)
        
        self.serverEntry = ttk.Entry(self, textvariable=controller.serverVar, justify='center')
        self.serverEntry.grid(row=0, column=1, sticky='ew', pady=4)
        self.serverEntry.config(state=DISABLED)
        
        
        ##############################################
        serverPortLabel = ttk.Label(self, text="JS8Call UDP Port")
        serverPortLabel.grid(row=1, column=0, sticky='e', padx=(0, 10), pady=4)
        
        self.serverPortEntry = ttk.Entry(self, textvariable=controller.serverPortVar, justify='center')
        self.serverPortEntry.grid(row=1, column=1, sticky='ew', pady=4)
        
        #############################################
        
        gpstypecomboLabel = ttk.Label(self, text="GPS Interface")
        gpstypecomboLabel.grid(row=2, column=0, sticky='e', padx=(0, 10), pady=4)
        
        type=0
        self.gpstypecombo = ttk.Combobox(self, state='readonly')
        self.gpstypecombo.bind('<<ComboboxSelected>>', self.comchange)    
       
        if platform.system()=='Windows':
            self.gpstypecombo['values']= ("None", "com port", "GPSD", "Network", "Manual", "Windows Location Services")
        else:
            self.gpstypecombo['values']= ("None", "com port", "GPSD", "Network", "Manual")

        if controller.gpsOption=="None":
            type = 0
        elif controller.gpsOption=="com port":
            type=1
        elif controller.gpsOption=="Network":
            type=3
        elif controller.gpsOption=="Manual":
            type=4
        elif controller.gpsOption=="Windows Location Services":
            type=5
        else:
            type=2
        self.gpstypecombo.current(type) #set the selected item
        self.gpstypecombo.grid(row=2, column=1, sticky='ew', pady=4)
        ###################################################
        

        self.comportLabel = ttk.Label(self, text="GPS COM Port")
        self.comportLabel.grid(row=3, column=0, sticky='e', padx=(0, 10), pady=4)
        
        self.comportEntry = ttk.Entry(self, textvariable=controller.gpsComPortVar, justify='center')
        self.comportEntry.grid(row=3, column=1, sticky='ew', pady=4)
        
        ##############################################
        
        #############################################
        self.comportspeedLabel = ttk.Label(self, text="GPS COM Port Speed")
        self.comportspeedLabel.grid(row=4, column=0, sticky='e', padx=(0, 10), pady=4)
        
        self.comportspeedEntry = ttk.Entry(self, textvariable=controller.gpsComPortSpeedVar, justify='center')
        self.comportspeedEntry.grid(row=4, column=1, sticky='ew', pady=4)
        
        typeString = self.gpstypecombo.get()
        if typeString=="com port" or typeString=="Network" or typeString=="Manual":
            self.comportEntry.configure(state='normal')
            self.comportspeedEntry.configure(state='normal')
            if (typeString=="Network"):
                self.comportspeedLabel.configure(text="GPS TCP Port")
                self.comportLabel.configure(text="GPS IP Address")
            
            elif self.gpstypecombo.get()=="Manual":
                self.comportspeedEntry.configure(state='disabled')
                self.comportspeedLabel.configure(text="GPS TCP Port")
                self.comportLabel.configure(text="Maidenhead Locator")
            
        else:
            self.comportEntry.configure(state='disabled')
            self.comportspeedEntry.configure(state='disabled')
         
        ##############################################
        
        maidPrecisionLabel = ttk.Label(self, text="GPS Precision")
        maidPrecisionLabel.grid(row=5, column=0, sticky='e', padx=(0, 10), pady=4)
        
        self.maidPrecisionEntry = ttk.Entry(self, textvariable=controller.maidPreceision, justify='center')
        self.maidPrecisionEntry.grid(row=5, column=1, sticky='ew', pady=4)
        
        ###############################################

        autotimeLabel = ttk.Label(self, text="Auto Time (mins)")
        autotimeLabel.grid(row=6, column=0, sticky='e', padx=(0, 10), pady=4)
        
        self.autotimeEntry = ttk.Entry(self, textvariable=controller.autoTimeVar, justify='center')
        self.autotimeEntry.grid(row=6, column=1, sticky='ew', pady=4)
        ###################################################
        
        
        autoonstartLabel = ttk.Label(self, text="Auto on Startup")
        autoonstartLabel.grid(row=7, column=0, sticky='e', padx=(0, 10), pady=4)
        
        
        self.autoonstartcombo = ttk.Combobox(self, state='readonly')
        #self.gpstypecombo.bind('<<ComboboxSelected>>', self.comboChange)    
        self.autoonstartcombo['values']= ("No", "Yes")
        self.autoonstartcombo.current(controller.autoatstart) #set the selected item
        self.autoonstartcombo.grid(row=7, column=1, sticky='ew', pady=4)
        ###########################################################

        
        autodefaultLabel = ttk.Label(self, text="Default Auto Action")
        autodefaultLabel.grid(row=8, column=0, sticky='e', padx=(0, 10), pady=4)
        
        self.autodefaultcombo = ttk.Combobox(self, state='readonly')
        #self.gpstypecombo.bind('<<ComboboxSelected>>', self.comboChange)    
       # self.autodefaultcombo['values']= ("Auto Set Grid", "Auto TX Grid")
        self.autodefaultcombo['values']= ("Auto update JS8Call Grid", "Auto TX Grid to APRSIS", "Auto TX Grid to APRSIS and Update JS8Call Grid")
 
        self.autodefaultcombo.current(controller.autooption) #set the selected item
        self.autodefaultcombo.grid(row=8, column=1, sticky='ew', pady=4)
        ###########################################################
 
        
        showdebugLabel = ttk.Label(self, text="Show debug output")
        showdebugLabel.grid(row=9, column=0, sticky='e', padx=(0, 10), pady=4)
        
        self.showdebugcombo = ttk.Combobox(self, state='readonly')
        #self.gpstypecombo.bind('<<ComboboxSelected>>', self.comboChange)    
        self.showdebugcombo['values']= ("No", "Yes")
        self.showdebugcombo.current(controller.showoutput) #set the selected item
        self.showdebugcombo.grid(row=9, column=1, sticky='ew', pady=4)
        ###########################################################
        
        
        self.saveButton = ttk.Button(self, text="Save", command=lambda:self.saveSettingsToFile(controller))
        self.saveButton.grid(row=10, column=1, sticky='e', pady=(12, 0))
        
        aboutMeLabel = ttk.Label(self, text="http://m0iax.com/findme", foreground=HINT_COLOUR, cursor='hand2')
        aboutMeLabel.grid(row=11, column=0, columnspan=2, pady=(20, 0))
        aboutMeLabel.bind("<Button-1>", lambda e: callback("http://m0iax.com/findme"))
        
class GPSPage(ttk.Frame):

    def __init__(self, parent, controller):
        
        ttk.Frame.__init__(self, parent, padding=16)
        
        self.controller = controller
        
        self.var1 = StringVar()
        self.var2 = StringVar()
        self.latlonvar = StringVar()
        
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        
        titleLabel = ttk.Label(self, text="Maidenhead Locator", font=('TkDefaultFont', 18))
        titleLabel.grid(row=0, column=0, columnspan=2, pady=(8, 8))
        
        gridrefEntry = ttk.Entry(self, textvariable=controller.var1, justify='center', font=('TkDefaultFont', 28), width=12)
        gridrefEntry.grid(row=1, column=0, columnspan=2, sticky='ew')
        
        latlonEntry = ttk.Entry(self, textvariable=controller.latlonvar, justify='center')
        latlonEntry.grid(row=2, column=0, columnspan=2, sticky='ew', pady=(8, 0))
        
        getGridButton = ttk.Button(self, text="Get Grid from GPS", command=self.getGridRef)
        getGridButton.grid(row=3, column=0, columnspan=2, sticky='ew', pady=(16, 8))
         
        self.setJS8CallGridButton = ttk.Button(self, text="Send Grid to JS8Call", command=lambda: controller.sendGridToJS8Call(gridrefEntry.get()))
        self.setJS8CallGridButton.grid(row=4, column=0, sticky='ew', padx=(0, 4))
        self.setJS8CallGridButton.configure(state='disabled')
        
        self.sendJS8CallALLCALLButton = ttk.Button(self, text="TX Grid", command=lambda: controller.sendGridToALLCALL(gridrefEntry.get()))
        self.sendJS8CallALLCALLButton.grid(row=4, column=1, sticky='ew', padx=(4, 0))
        self.sendJS8CallALLCALLButton.configure(state='disabled')
    
    
    def getGridRef(self):
        
        if self.controller.useManualPosition:
            mh=self.controller.manualposition
        else:
            mh = self.controller.getGrid()
        
        if mh!= "No Fix" and mh!='JJ00aa00':
                self.setJS8CallGridButton.configure(state='normal')
                self.sendJS8CallALLCALLButton.configure(state='normal')
                #self.latlonButton.configure(state='normal')
                #self.ngrStr.set(ngr)
        else:
                self.setJS8CallGridButton.configure(state='disabled')
                self.sendJS8CallALLCALLButton.configure(state='disabled')
                #self.latlonButton.configure(state='normal')
#                self.ngrStr.set('No Fix')
#                self.var1.set('No Fix')
#                self.latlonvar.set('No Fix')
class MessagePage(ttk.Frame):
    def createMessageString(self):
        messageString=""
        mode=""
        if self.combo.get()=="Email":
            mode="EMAIL-2"
        elif self.combo.get()=="SMS":
            mode = "SMSGTE"
        elif self.combo.get()=="APRS":
            mode=self.combo.get()
        elif self.combo.get()=="SOTA Spot":
            mode="SOTA"
        
        if self.tocall.get()=="":
            if mode!="SOTA":
                return "Error, no email address is set"
        
        if mode=="SOTA":
            if self.sotafreq.get()=="" or self.sotaMode.get()=="" or self.sotaref.get()=="" or self.sotaNote=="":
                return "Error, please enter a value in all the SOTA Fields."
        else:
            text=self.st.get('1.0', 'end-1c')  # Get all text in widget.
            if text=="":
                return "Error, message is empty, please enter a message to send"
        
        mode = mode.ljust(9)

        number = self.controller.seq
        number = format(number, '02d')
        if self.combo.get()=="Email":
            message = "@APRSIS CMD :"+mode+":"+self.tocall.get()+" "+text+"{"+number+"}"
        elif self.combo.get()=="APRS":
            tocallsign=self.tocall.get()
            tocallsign=tocallsign.ljust(9)
            message = "@APRSIS CMD :"+tocallsign+":"+text+"{"+number+"}"
        elif self.combo.get()=="SOTA Spot":
            tocallsign="APRS2SOTA"
            tocallsign=tocallsign.ljust(9)
            msgString = self.sotaref.get()+";"+self.sotafreq.get()+";"+self.sotaMode.get()+" "+self.sotaNote.get()
            message = "@APRSIS CMD :"+tocallsign+":"+msgString+"{"+number+"}"
        else: 
            message = "@APRSIS CMD :"+mode+":@"+self.tocall.get()+" "+text+"{"+number+"}"
        
        self.controller.seq=self.controller.seq+1
        #APRS sequence number is 2 char, so reset if >99
        if self.controller.seq>99:
            self.controller.seq=1
        
        messageString = message #mode+" "+self.tocall.get()+" "+text
        return messageString

    def setAPRSMessage(self):
        messageType=js8callAPIsupport.TYPE_TX_SETMESSAGE
        
        messageString=self.createMessageString()
        
        if messageString.startswith("Error"):
            self.controller.showMessage(js8callAPIsupport.MSG_ERROR, messageString)
            return
    
        self.controller.sendMessage(messageType, messageString)
        
        self.controller.showMessage(js8callAPIsupport.MSG_INFO, "Message text set in JS8Call, please use JS8Call to send the message.")
            
    def txAPRSMessage(self):
        messageType=js8callAPIsupport.TYPE_TX_SEND
        messageString=self.createMessageString()
        
        if messageString.startswith("Error"):
            return
        
        self.controller.sendMessage(messageType, messageString)
        self.controller.showMessage(js8callAPIsupport.MSG_INFO,"Message sent to JS8Call. It will now transmit the message.")

    def comboChange(self, event):
        mode = self.combo.get()
        if mode=="APRS":
            self.callLbl.config(text='Enter Callsign (including SSID)')
        elif mode=="Email":
            self.callLbl.config(text='Enter Email Address to send to')
        elif mode=="SMS":
            self.callLbl.config(text='Enter cell phone number')
        elif mode=="SOTA Spot":
            self.callLbl.config(text='Will be sent to APRS2SOTA')

        self.configureForm(mode)

    def configureForm(self, mode):
        if mode=="SOTA Spot":
            for field in (self.sotaref, self.sotafreq, self.sotaNote):
                field.configure(state='normal')
            self.sotaMode.configure(state='readonly')
            # remember what was typed, unless SOTA is already showing
            if str(self.tocall.cget('state'))!='readonly':
                self.typedCall = self.tocall.get()
                self.tocall.delete(0,END)
                self.tocall.insert(0,"APRS2SOTA")
                self.tocall.configure(state='readonly')
            
            self.st.configure(state='normal')
            self.st.delete('1.0', END)
            self.st.insert('1.0',"Enter SOTA Spot details in boxes below. Complete all 4.")
            self.st.configure(state='disabled', foreground=DISABLED_FG, background=DISABLED_BG)
        else:
            if str(self.tocall.cget('state'))=='readonly':
                self.tocall.configure(state='normal')
                self.tocall.delete(0,END)
                self.tocall.insert(0,self.typedCall)
            
            for field in (self.sotaref, self.sotafreq, self.sotaMode, self.sotaNote):
                field.configure(state='disabled')
            
            self.st.configure(state='normal', foreground=TEXT_COLOUR, background=FIELD_COLOUR)
            self.st.delete('1.0', END)
    def addy(self,y):
        y=y+0.08
        return y
    def __init__(self, parent, controller):
        ttk.Frame.__init__(self, parent, padding=16)
        
        self.controller=controller
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        
        ############################################################
        #                 APRS Messaging form                     #
        ############################################################
        self.aprstypelabel = ttk.Label(self, text="APRS Message Type")
        self.aprstypelabel.grid(row=0, column=0, sticky='w')
        self.combo = ttk.Combobox(self, state='readonly')
        self.combo.bind('<<ComboboxSelected>>', self.comboChange)    
        self.combo['values']= ("Email", "SMS", "APRS","SOTA Spot")
        self.combo.current(0) #set the selected item
        self.combo.grid(row=1, column=0, sticky='ew', padx=(0, 6))
        
        self.lbl1 = ttk.Label(self, text="JS8Call Mode")
        self.lbl1.grid(row=0, column=1, sticky='w', padx=(6, 0))
        self.combo2 = ttk.Combobox(self, state='readonly')
        self.combo2['values']= ("Normal")
        self.combo2.current(0) #set the selected item
        self.combo2.grid(row=1, column=1, sticky='ew', padx=(6, 0))
        
        self.callLbl = ttk.Label(self, text="Enter Email Address")
        self.callLbl.grid(row=2, column=0, columnspan=2, sticky='w', pady=(10, 0))
        self.tocall = ttk.Entry(self)
        self.tocall.grid(row=3, column=0, columnspan=2, sticky='ew')
        
        self.msgLabel = ttk.Label(self, text="Message Text")
        self.msgLabel.grid(row=4, column=0, columnspan=2, sticky='w', pady=(10, 0))
        self.st = ScrolledText(self, height=4, width=40, wrap='word', font='TkDefaultFont',
                               background=FIELD_COLOUR, foreground=TEXT_COLOUR, insertbackground=TEXT_COLOUR)
        self.st.grid(row=5, column=0, columnspan=2, sticky='nsew')
        self.rowconfigure(5, weight=1)
        
        ############################################################
        #                     SOTA Spot fields                     #
        ############################################################
        sota = ttk.LabelFrame(self, text="SOTA Spot", padding=8)
        sota.grid(row=6, column=0, columnspan=2, sticky='ew', pady=(12, 0))
        sota.columnconfigure(1, weight=1)
        sota.columnconfigure(3, weight=1)
        
        self.sotarefLbl = ttk.Label(sota, text="SOTA Ref")
        self.sotarefLbl.grid(row=0, column=0, sticky='e', padx=(0, 6))
        self.sotaref = ttk.Entry(sota, width=10, state='disabled')
        self.sotaref.grid(row=0, column=1, sticky='ew')
        
        self.sotafreqLbl = ttk.Label(sota, text="Frequency")
        self.sotafreqLbl.grid(row=0, column=2, sticky='e', padx=(12, 6))
        self.sotafreq = ttk.Entry(sota, width=10, state='disabled')
        self.sotafreq.grid(row=0, column=3, sticky='ew')
        
        self.sotaModeLbl = ttk.Label(sota, text="Mode")
        self.sotaModeLbl.grid(row=1, column=0, sticky='e', padx=(0, 6), pady=(6, 0))
        self.sotaMode = ttk.Combobox(sota, width=8)
        # AM,CW,DATA,DV,FM,SSB,OTHER 
        self.sotaMode['values']= ("DATA", "AM", "CW","DV", "FM", "SSB", "OTHER")
        self.sotaMode.current(0) #set the selected item
        self.sotaMode.configure(state='disabled')
        self.sotaMode.grid(row=1, column=1, sticky='ew', pady=(6, 0))
        
        self.sotaNoteLbl = ttk.Label(sota, text="Note")
        self.sotaNoteLbl.grid(row=1, column=2, sticky='e', padx=(12, 6), pady=(6, 0))
        self.sotaNote = ttk.Entry(sota, width=10, state='disabled')
        self.sotaNote.grid(row=1, column=3, sticky='ew', pady=(6, 0))
        
        buttons = ttk.Frame(self)
        buttons.grid(row=7, column=0, columnspan=2, sticky='e', pady=(12, 0))
        self.btn = ttk.Button(buttons, text="Set JS8Call Text", command=self.setAPRSMessage)
        self.btn.grid(row=0, column=0, padx=(0, 8))
        self.btn2 = ttk.Button(buttons, text="TX With JS8Call", command=self.txAPRSMessage, default='active')
        self.btn2.grid(row=0, column=1)
        
        self.note3label = ttk.Label(self, text="SOTA Spot needs registration, see https://www.sotaspots.co.uk/Aprs2Sota_Info.php", foreground=HINT_COLOUR, wraplength=440, cursor='hand2')
        self.note3label.grid(row=8, column=0, columnspan=2, sticky='w', pady=(10, 0))
        self.note3label.bind("<Button-1>", lambda e: callback("https://www.sotaspots.co.uk/Aprs2Sota_Info.php"))
       
class App(Tk):
    def showMessage(self, messagetype, messageString):
        if messagetype==MSG_ERROR:
            messagebox.showerror("Error", messageString)
        elif messagetype==MSG_WARN:
            messagebox.showwarning("Warning",messageString)
        elif messagetype==MSG_INFO:
            messagebox.showinfo("Information",messageString)
    
    def sendMessage(self, messageType,messageText):
        self.api.sendMessage(messageType,messageText)
    
    def getGrid(self):
        
        if self.useManualPosition==False and self.gpsl==None:
            print('GPS Listener not running. Update settings and try again.')
           # js8callAPIsupport.js8CallUDPAPICalls.showMessage(MSG_ERROR, getStatus()))
            self.showMessage('ERROR', 'GPS Listener not running. Update settings and try again.')
            return
        if self.showoutput==1:
            print('Getting Grid from GPS')
        
        if self.useManualPosition:
            gpsText=self.manualposition
        else:
            gpsText = self.gpsl.getMaidenhead()
            
        if self.showoutput==1:
            print(gpsText)
        if gpsText==None:
            gpsText = "No Fix"
        
        ngr=None
        
        if self.gpsl!=None:
            ngr = self.gpsl.get_ngr()
        
        if gpsText!=None:
            if gpsText=='None':
                gpsText="No Fix"
                    #print("Got Grid "+gpsText)
            if ngr!=None:
                None
                #print("Got NGR "+ngr)
            
            latlon=''
        
            if self.useManualPosition==False:
                if self.gpsl.getStatus().startswith('Error'):
                    self.gpsText=self.gpsl.getStatus()
                    lat=None
                    lon=None
                    latlon=self.gpsl.getStatus()
                else:
                    lat=self.gpsl.getCurrentLat()
                    lon=self.gpsl.getCurrentLon()
            
                if lat!=None:
                    latf = f"{lat:.5f}"
                    lonf = f"{lon:.5f}"
                    latlon=str(latf)+', '+str(lonf)
            
            self.var1.set(gpsText)
            self.latlonvar.set(latlon)        
            
            return gpsText

#            if gpsText!= "No Fix" and gpsText!='JJ00aa00':
#                self.setJS8CallGridButton.configure(state='normal')
#                self.sendJS8CallALLCALLButton.configure(state='normal')
#                self.latlonButton.configure(state='normal')
                #self.ngrStr.set(ngr)
#            else:
#                self.setJS8CallGridButton.configure(state='disabled')
#                self.sendJS8CallALLCALLButton.configure(state='disabled')
#                self.latlonButton.configure(state='normal')
#                self.ngrStr.set('No Fix')
#                self.var1.set('No Fix')
#                self.latlonvar.set('No Fix')
            
            #if gpsText=='JJ00aa00':
                #self.ngrStr.set('No Fix')
    
   
    def show_frame(self, context):
        self.notebook.select(self.frames[context])

    def sendGridToALLCALL(self,gridText):
        if self.gpsl!=None:
            status=self.gpsl.getStatus()
        if self.useManualPosition==True:
            status="Manual Grid"
        
        self.api.sendGridToALLCALL(gridText, status)
    def sendGridToJS8Call(self, gridText):
        if self.gpsl!=None:
            status=self.gpsl.getStatus()
        if self.useManualPosition==True:
            status="Manual Grid"
            
        self.api.sendGridToJS8Call(gridText, status)
      
    def __exit__(self, exc_type, exc_val, exc_tb):
        print("Main Window is closing, call any function you'd like here!")

    def __enter__(self):
            # make a database connection and return it
        print('Starting')
    def ask_quit(self):
        if self.gpsl!=None:
            print('Shutting down GPS Listener')
            self.shutdownGPS()
            #self.gpsl.setReadGPS(False)
            #self.gpsl.join()
            
        print('Exiting. Thanks for using JS8CallUtils By M0IAX')
        self.destroy()  
    def update_timer(self):
        if self.autoGridToJS8Call.get()==0:
            self.initTimer()
            self.timerStr.set("Timer Not Active")
            
        if self.autoGridToJS8Call.get()==1:
            
            if self.timer<=0:
                self.initTimer()
            self.timer=self.timer-1
            t="Timer: " + str(self.timer)
            self.timerStr.set(t)
            
            if self.timer<=0:
                #print('Got to Zero')
                gridstr = self.getGrid()
                #print('grd ', gridstr)
                combotext=self.autocombo.get()
                #print("combo text ", combotext)
                if gridstr!=None and gridstr!='' and gridstr!="No Fix":
                    if combotext=="Auto update JS8Call Grid":
                        self.sendGridToJS8Call(gridstr)
                    if combotext=="Auto TX Grid to APRSIS":    
                        self.sendGridToALLCALL(gridstr)
                    if combotext=="Auto TX Grid to APRSIS and Update JS8Call Grid":    
                        self.sendGridToJS8Call(gridstr)
                        self.sendGridToALLCALL(gridstr)

                else:
                    print('No grid. enabld gps and wait for fix')        
                self.initTimer()
        self.after(1000, self.update_timer)
    #def update_status_timer(self):
    #    self.mainWindow.after(10000, self.update_status_timer)

    def initTimer(self):
            self.timer=self.MAX_TIMER
    def autocomboChange(self, event):
        return ''
    def comboChange(self, event):
        mode = self.combo.get()
        print("mode is "+mode+"<<")
        if mode=="APRS":
            self.callLbl.config(text='Enter Callsign (including SSID)')
        elif mode=="Email":
            self.callLbl.config(text='Enter Email Address to send to')
        elif mode=="SMS":
            self.callLbl.config(text='Enter cell phone number')
        elif mode=="SOTA Spot":
            self.callLbl.config(text='Will be sent to APRS2SOTA')
    def cb(self):
        None
        #if self.autoGridToJS8Call.get()==0:
        #    self.autoGridToJS8Call.set(1)
        #else:
        #    self.autoGridToJS8Call.set(0)
        #    self.timerStr.set("Timer Not Active")
    def shutdownGPS(self):
        if self.gpsl!=None:
            print('Shutting down GPS Listener')
                
            #self.gpsl.destroy()
            if isinstance(self.gpsl, networkGPSListener.netWorkGPS):
                self.gpsl.teminate()
                
            self.gpsl.setReadGPS(False)
            self.gpsl.join()
            self.gpsl=None
            
    def refreshSettings(self):
        
        self.useManualPosition=False
        self.settingValues = settings.Settings()

        self.showoutput = int(self.settingValues.getDebugSettingValue('showoutput'))
        
        self.timeinmins = int(self.settingValues.getAppSettingValue('autotimeperiod'))
        self.autoatstart = int(self.settingValues.getAppSettingValue('autoonatstart'))
        self.autooption = int(self.settingValues.getAppSettingValue('autoselectedoption'))

        self.autocombo.current(self.autooption) #set the selected item
        
        self.MAX_TIMER=self.timeinmins*60    
    
        self.serverPortVar = StringVar()
        self.serverVar = IntVar()
        
        self.serverPortVar.set(int(self.settingValues.getNetworkSettingValue('serverport')))
        self.serverVar.set(self.settingValues.getNetworkSettingValue('serverip'))
        
        self.gpsOption = self.settingValues.getGPSHardwareSettingValue('option')
    
        self.gpsComPortVar = StringVar()
        self.gpsComPortSpeedVar = StringVar()
        
        self.gpsComPortVar.set(self.settingValues.getGPSHardwareSettingValue('gpscomport'))
        self.gpsComPortSpeedVar.set(self.settingValues.getGPSHardwareSettingValue('gpsportspeed'))
        self.maidPreceision.set(self.settingValues.getAppSettingValue('precision'))
        self.autoTimeVar.set(self.settingValues.getAppSettingValue('autotimeperiod'))
        self.autoGridToJS8Call.set(self.settingValues.getAppSettingValue('autoonatstart'))
        
        self.autoGridCheck.configure(text="Enable Auto update every "+str(self.timeinmins)+" mins.")
        
        if self.gpsOption=='None':
            self.autoGridCheck.configure(state='disabled')
            self.autoGridToJS8Call.set(0)
        else:
            self.autoGridCheck.configure(state='normal')
            
            
        if self.gpsl!=None:
            self.gpsl.setPrecision(int(self.settingValues.getAppSettingValue('precision')))
            self.gpsl.setShowDebug(self.showoutput)
            
        if self.gpsOptionBeforeRefresh!=self.gpsOption:
            if self.gpsl!=None:
                print('Shutting down GPS Listener')
                
                #self.gpsl.destroy()
                if isinstance(self.gpsl, networkGPSListener.netWorkGPS):
                    self.gpsl.teminate()
                
                self.gpsl.setReadGPS(False)
                self.gpsl.join()
                self.gpsl=None
                
            if self.gpsOption!='None':
                print('Determine GPS Listener')
                if self.gpsOption=='GPSD':
                    print('Starting GPSD GPS Listener')
                    self.gpsl = gpsdGPSListener.GpsListener( self.settingValues.getAppSettingValue('precision'),
                                                            self.showoutput)
                elif self.gpsOption=='Network':
                    print('Starting Network GPS Listener')
                    self.gpsl = networkGPSListener.netWorkGPS(self.settingValues.getGPSHardwareSettingValue('gpscomport'),
                                                            self.settingValues.getGPSHardwareSettingValue('gpsportspeed'),
                                                            self.settingValues.getAppSettingValue('precision'),
                                                            self.showoutput)   
                elif self.gpsOption=='Windows Location Services':
                    print('Using Windows Location Services')
                    self.gpsl = windowsLocation.locationservices(self.settingValues.getAppSettingValue('precision'),
                                                            self.showoutput)  
                elif self.gpsOption=='Manual':
                    print('Manual Position, not suing GPS')
                
                    self.useManualPosition=True
                    self.manualposition=self.settingValues.getGPSHardwareSettingValue('gpscomport')                                     
                else:
                    print('Running serial gps again')
                    self.gpsl = serialGPSlistener.GPSListener(self.settingValues.getGPSHardwareSettingValue('gpscomport'),
                                                            self.settingValues.getGPSHardwareSettingValue('gpsportspeed'),
                                                            self.settingValues.getAppSettingValue('precision'),
                                                            self.showoutput
                                                            )
                if self.gpsl!=None:
                    self.gpsl.start()
            else:
                print('Setting thread to None')
                self.gpsl=None    
        self.gpsOptionBeforeRefresh=self.gpsOption
            

    def __init__(self, *args, **kwargs):
        Tk.__init__(self, *args, **kwargs)
        
        self.seq=1
        
        self.settingValues = settings.Settings()
        
        self.showoutput = int(self.settingValues.getDebugSettingValue('showoutput'))
        
        self.timeinmins = int(self.settingValues.getAppSettingValue('autotimeperiod'))
        self.autoatstart = int(self.settingValues.getAppSettingValue('autoonatstart'))
        self.autooption = int(self.settingValues.getAppSettingValue('autoselectedoption'))

        #self.autocombo.set(self.autooption)
        
        self.MAX_TIMER=self.timeinmins*60    
    
        self.serverPortVar = StringVar()
        self.serverVar = IntVar()
        
        self.serverPortVar.set(int(self.settingValues.getNetworkSettingValue('serverport')))
        self.serverVar.set(self.settingValues.getNetworkSettingValue('serverip'))
        
        self.api = js8callAPIsupport.js8CallUDPAPICalls(self.settingValues.getNetworkSettingValue('serverip'),
                                                        int(self.settingValues.getNetworkSettingValue('serverport')))
        
        self.gpsOption = self.settingValues.getGPSHardwareSettingValue('option')
    
        self.gpsComPortVar = StringVar()
        self.gpsComPortSpeedVar = StringVar()
        
        self.gpsComPortSpeedVar = self.settingValues.getGPSHardwareSettingValue('gpsportspeed')
        self.gpsComPortVar = self.settingValues.getGPSHardwareSettingValue('gpscomport') 
        
        self.gpsOptionBeforeRefresh = self.gpsOption
        
        self.useManualPosition=False
        
        self.gpsl=None
        
        if self.gpsOption!="None":
            print("GPS Option "+self.gpsOption)
            if self.gpsOption=='GPSD':
                self.gpsl = gpsdGPSListener.GpsListener( self.settingValues.getAppSettingValue('precision'),
                                                        self.showoutput
                                                        )
            elif self.gpsOption=='Network':
                self.gpsl = networkGPSListener.netWorkGPS(self.settingValues.getGPSHardwareSettingValue('gpscomport'),
                                                            self.settingValues.getGPSHardwareSettingValue('gpsportspeed'),
                                                            self.settingValues.getAppSettingValue('precision'),
                                                            self.showoutput)  
            elif self.gpsOption=='Windows Location Services':
                    print('Using Windows Location Services')
                    self.gpsl = windowsLocation.locationservices(
                                                            self.settingValues.getAppSettingValue('precision'),
                                                            self.showoutput)  

            elif self.gpsOption=='Manual':
                self.useManualPosition=True
                self.manualposition=self.settingValues.getGPSHardwareSettingValue('gpscomport')                                      
            else:
                self.gpsl = serialGPSlistener.GPSListener(self.settingValues.getGPSHardwareSettingValue('gpscomport'),
                                                        self.settingValues.getGPSHardwareSettingValue('gpsportspeed'),
                                                        self.settingValues.getAppSettingValue('precision'),
                                                        self.showoutput
                                                        )
        
            if self.gpsl!=None:
                self.gpsl.start()

        self.title("JS8Call Utilities by M0IAX")
        applyStyle(self)
        
        self.gpsComPortVar = StringVar()
        self.gpsComPortSpeedVar = StringVar()
        self.maidPreceision = StringVar()
        self.autoTimeVar = StringVar()
        self.autoGridToJS8Call = IntVar()
        
        self.var1 = StringVar()
        self.var2 = StringVar()
        self.latlonvar = StringVar()
        
        #set default values
        self.gpsComPortVar.set(self.settingValues.getGPSHardwareSettingValue('gpscomport'))
        self.gpsComPortSpeedVar.set(self.settingValues.getGPSHardwareSettingValue('gpsportspeed'))
        self.maidPreceision.set(self.settingValues.getAppSettingValue('precision'))
        self.autoTimeVar.set(self.settingValues.getAppSettingValue('autotimeperiod'))
        self.autoGridToJS8Call.set(self.settingValues.getAppSettingValue('autoonatstart'))
        
        if self.useManualPosition:
            self.var1.set(self.manualposition)
            
        #Main window: one tab per page
        main = ttk.Frame(self, padding=12)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(0, weight=1)
        
        self.notebook = ttk.Notebook(main)
        self.notebook.grid(row=0, column=0, sticky='nsew')
        
        self.frames = {}

        for F, tabName in ((GPSPage, "GPS"), (MessagePage, "APRS Message"), (SettingsPage, "Settings")):
            frame = F(self.notebook, self)
            self.frames[F] = frame
            self.notebook.add(frame, text=tabName)
            
        self.show_frame(GPSPage)

        bottomFrame = ttk.LabelFrame(main, text="Auto update", padding=10)
        bottomFrame.grid(row=1, column=0, sticky='ew', pady=(12, 0))
        bottomFrame.columnconfigure(0, weight=1)
                
        self.autocombo = ttk.Combobox(bottomFrame, state='readonly')
        self.autocombo.bind('<<ComboboxSelected>>', self.autocomboChange)    
        self.autocombo['values']= ("Auto update JS8Call Grid", "Auto TX Grid to APRSIS", "Auto TX Grid to APRSIS and Update JS8Call Grid")
        self.autocombo.current(self.autooption) #set the selected item
        self.autocombo.grid(row=0, column=0, columnspan=2, sticky='ew')
    
        self.autoGridToJS8Call = IntVar(value=self.autoatstart)
        self.autoGridCheck = ttk.Checkbutton(bottomFrame, text="Enable Auto update every "+str(self.timeinmins)+" mins.", variable=self.autoGridToJS8Call, command=self.cb)
        self.autoGridCheck.grid(row=1, column=0, sticky='w', pady=(8, 0))

        if self.gpsOption=='None':
            self.autoGridCheck.configure(state='disabled')
            self.autoGridToJS8Call.set(0)
        else:
            self.autoGridCheck.configure(state='normal')
        
        self.timer=60 #Set timer to 60 for the first tx GPS should have a lock in that time
        self.timerStr = StringVar()
        
        self.timerStr.set("Timer Not Active")
        self.timerlabel = ttk.Label(bottomFrame, textvariable=self.timerStr, foreground=HINT_COLOUR)
        self.timerlabel.grid(row=1, column=1, sticky='e', pady=(8, 0))
        
        self.minsize(520, 0)
        
        self.update_timer()
        #self.update_status_timer()
        
        self.update_timer()
        #self.update_status_timer()
        
    
try:

    app = App()
    app.protocol("WM_DELETE_WINDOW", app.ask_quit)
    app.mainloop()
    
finally:
    print('End of line')
