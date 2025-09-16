import datetime
today = datetime.date.today()
file = '_Sensor1.csv'
string = str(today) + file
print(string)                 # 2021-10-19
# print(today.year)            # 2021
# print(today.month)           # 10
# print(today.day)             # 19
# print(today.weekday())       # 1    ( 因為是星期二，所以是 1 )
# print(today.isoweekday())    # 2    ( 因為是星期二，所以是 2 )
# print(today.isocalendar())   # (2021, 42, 2)  ( 第三個數字是星期二，所以是 2 )
# print(today.isoformat())     # 2021-10-19
# print(today.ctime())         # Tue Oct 19 00:00:00 2021
# print(today.strftime("%H:%M:%S"))    # 2021.10.19
