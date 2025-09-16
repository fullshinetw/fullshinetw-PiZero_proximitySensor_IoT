import threading
import time
import RPi.GPIO as GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)


class Button(threading.Thread):
    """A Thread that monitors a GPIO button"""
    def __init__(self, channel):
        threading.Thread.__init__(self)
        self._pressed = False
        self.channel = channel
        # set up pin as input
        GPIO.setup(self.channel, GPIO.IN)
        # terminate this thread when main program finishes
        self.daemon = True
         # start thread running
        self.start()
    def pressed(self):
        if self._pressed:
        # clear the pressed flag now we have detected it
            self._pressed = False
            return True
        else:
            return False
      
    def run(self):
        previous = None
        while 1:
        # read gpio channel
            current = GPIO.input(self.channel)
            time.sleep(0.01) # wait 10 ms
            # detect change from 1 to 0 (a button press)
            if current == False and previous == True:
                self._pressed = True
                # wait for flag to be cleared
                while self._pressed:
                    time.sleep(0.05) # wait 50 ms
            previous = current

def onButtonPress():
    print('Button has been pressed!')
    
def onButton2Press():
    print('Button2 has been pressed!')

# create a button thread for a button on pin 11
button = Button(23)
button2 = Button(24)

while True:
  # check if button has been pressed
  if button.pressed():
      onButtonPress()
  if button2.pressed():
      onButton2Press()
