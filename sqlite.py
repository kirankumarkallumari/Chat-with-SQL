import sqlite3
#connect to sqlite
connection = sqlite3.connect("student.db")

##create a cursor object to insert record, create table
cursor = connection.cursor()

#create the table

table_info = """
CREATE TABLE STUDENT(NAME VARCHAR(25),
CLASS VARCHAR(25),SECTION VARCHAR(25),MARKS INT)
"""

cursor.execute(table_info)

#insert some records 
cursor.execute(''' INSERT INTO STUDENT VALUES('KIRAN','DATA SCIENCE','A',90)''')
cursor.execute('''INSERT INTO STUDENT VALUES('JOHN','DATA SCIENCE','B',100)''')
cursor.execute(''' INSERT INTO STUDENT VALUES('FUKESH','DATA SCIENCE','A',86)''')
cursor.execute('''INSERT INTO STUDENT VALUES('RAMESH','DEVOPS','A',59)''')
cursor.execute('''INSERT INTO STUDENT VALUES('SURESH','DEVOPS','A',35)''')

##display all the records 
print("The inserted records are")
data = cursor.execute(''' SELECT * FROM STUDENT''')
for row in data:
    print(row)
  

##commit you changes in database
connection.commit()
connection.close()