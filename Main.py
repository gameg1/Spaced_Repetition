import os
import argparse 
import random
import sqlite3
from tkinter import *
from tkinter import ttk
SHOEBOX_PATH = "./Shoebox/"
SHOEBOX_FILES = ("inbox","level_1","level_2","level_3","level_4","level_5","level_6","level_7","outbox")
PROFILE_PATH = "./Profile/"
Pattern = ((2, 1), (3, 1), (2, 1), (4, 1), (2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (5, 1), (4, 2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (4, 1), (2, 1), (3, 1), (2, 1), (6, 1), (2, 1), (3, 1), (2, 1), (5, 1), (4, 2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (4, 1), (2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (5, 1), (4, 2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (4, 1), (2, 1), (3, 1), (2, 1), (7, 1), (2, 1), (3, 1), (6, 1), (5, 1), (4, 2, 1), (3, 1), (2, 1), 1)


def main():
    setup_database()
#    validate_shoebox()
    user = validate_profile()# TODO: Return current user's ID
    # parser = argparse.ArgumentParser()
    # parser.add_argument("-a","--add", nargs = 2, dest="cue_card",metavar=("question","answer"), help = "Adds a Cue card to your inbox")
    # parser.add_argument("-l","--look", action= "store_true")
    # parser.add_argument("-d","--daily",action="store_true")
    # args = parser.parse_args()
    # if args.cue_card:
    #     add_note(Q=args.cue_card[0], A=args.cue_card[1])
    # if args.look:
    #     look_notes()
    # if args.daily:
    #     daily_spaced_rep()


    # using Tkinter to create an gui application
    root = Tk()

    # Title of app
    root.title("Shoebox Spaced repitition")

    root.columnconfigure(0, weight = 1,minsize=120)
    root.rowconfigure(0,weight = 1,minsize= 240)
    mainframe = Frame(root)
    mainframe.grid(column=0,row=0,sticky="nsew")
    mainframe.columnconfigure(0, weight = 1)
    mainframe.rowconfigure([0,1,2,3,4],weight= 1)
    lbl = ttk.Label(mainframe, text = user.name,anchor= "center")
    lbl.grid(column=0,row=0,sticky="nsew")
    btn1 = ttk.Button(mainframe, text = "Daily", command=on_click)
    btn1.grid(column=0,row=1,sticky="nsew")
    btn2 = ttk.Button(mainframe, text = "Notes")
    btn2.grid(column=0, row = 2,sticky="nsew")
    btn3 = ttk.Button(mainframe, text = "Settings")
    btn3.grid(column=0, row = 3,sticky="nsew")
    btn4 = ttk.Button(mainframe, text = "Quit")
    btn4.grid(column=0, row = 4,sticky="nsew",padx=10, pady=10)

    
    # Opens window of app.
    root.mainloop()

def on_click():
    print()

def add_note(Q,A):
    """Adds a cue card to the inbox as a question/answer pair"""
    # try:
    #     with open(SHOEBOX_PATH + SHOEBOX_FILES[0],"a") as file:
    #         print(f"{Q}, {A}", file=file)
    #         print("Cuecard has been added with")
    # except FileNotFoundError:
    #     print("Error, Inbox file not found")
    #     exit(1)

    conn = sqlite3.connect("Shoebox.db")
    cur = conn.cursor()

    cur.execute("SELECT ID from profiles")
    user_id = cur.fetchone()[0]
    # Inset QA card into notecard table
    cur.execute("INSERT INTO notes (question, answer, zone) VALUES (?, ?, ?)", (Q, A, 0))
    cur.execute(f"SELECT LAST_INSERT_ROWID()")
    note_id = cur.fetchone()[0]
    conn.commit()
    # Insert a relationship between user and profile.
    cur.execute(f"INSERT INTO has_notes VALUES ({user_id},{note_id})")
    conn.commit()

    conn.close()




def look_notes():
    """Prints out a list of all questions and answers for each area"""
    #TODO, Parse these files as csv files properly.
    #TODO, Paree questions with LeTeX.

    conn = sqlite3.connect("Shoebox.db")
    cur = conn.cursor()
    for i in range(0,9):
        # TODO: Use Load_Note Here
        cur.execute(f"SELECT * FROM notes WHERE zone = {i}")
        notes = cur.fetchall()
        zone = f"Zone {i}"
        print(f"{zone:_^16s}")
        for note in notes:
            print(f"Q: {note[1]}|A: {note[2]}")

    conn.commit()
    conn.close()



# TODO: Simplefy/breakup this function into smaller functions, then intergrate the database.
def daily_spaced_rep():
    notes = {1:[],2:[],3:[],4:[],5:[],6:[],7:[]}
    # TODO : Simplify daily patern of Leitner Box
    # grab user info
    profile:user = get_user_info()
    # load notes from database into program:
    for zone in notes.keys():
        notes[zone] = load_notes(profile, zone)



    # move an amount of files from inbox to level 1 based on setting Randomly
    zone_0_notes = load_notes(profile, 0)
    if len(zone_0_notes) < profile.amount:
        print("Error: Not enough notes in zone 0, add more notes or change user settings.")
        exit(2)
    else:
        random.shuffle(zone_0_notes)
        sub_list = zone_0_notes[:profile.amount]
        for note in sub_list:
            move_note(note, 1)
        notes[1] = sub_list
    
    # find which levels to study on based on the day.
    levels = Pattern[(profile.day) % len(Pattern)]
    # for each level;
    for level in levels:
        print(f"Level: {level}")
        while len(notes[level]) > 0:
        # pick a question at random.
            random.shuffle(notes[level])
            # show the question to the user
            print(notes[level][0].question)
            # wait untill the user wants to see the answer
            input("press any key to show the answer.")
            # show the answer
            print(notes[level][0].answer)
            # ask if they got this correct
            user_input = input("Did you get this correct? y/N:")
            # if they did, move to the next level
            if user_input.lower() in ("y","yes","yep"):
                if level != 7:
                    notes[level+1].append(notes[level][0])
                else:
                    with open(SHOEBOX_PATH+"outbox",'a') as file:
                        print(notes[7][0].question + ", "+ notes[7][0].answer, file=file)
                notes[level].pop(0)
            # if not, move back to level one
            else:
                if level != 1:
                    notes[1].append(notes[level][0])
                    notes[level].pop(0)
    # Write notes back into files:
    for zone,cards in notes.items():
        for card in cards:
            move_note(card, zone)

    # Update user's day count
    update_user(profile)
    print("Thank you for completing your daily.")

def setup_database():
    """ Creates/connects to database file""" # use :memory: to create an in memory database.
    conn = sqlite3.connect('Shoebox.db')
    cur =conn.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS profiles (
                    ID INTEGER PRIMARY KEY,
                    user_name TEXT,
                    day INTEGER,
                    amount INTEGER
                    )""")
    conn.commit()
    cur.execute("""CREATE TABLE IF NOT EXISTS notes (
                    ID INTEGER PRIMARY KEY,
                    question TEXT,
                    answer TEXT,
                    zone INT
                    )""")
    conn.commit()
    cur.execute("""CREATE TABLE IF NOT EXISTS has_notes (
                    profile_id int,
                    note_id int,
                    PRIMARY KEY (profile_id, note_id),
                    FOREIGN KEY (profile_id) REFERENCES profiles(ID),
                    FOREIGN KEY (note_id) REFERENCES notes(ID)
                    )""")
    conn.commit()
    conn.close()

def validate_profile():
    """ Validates files for the user's profile if they dont exist"""

    conn = sqlite3.connect('Shoebox.db')
    cur = conn.cursor()
    cur.execute("Select Count(*) From profiles")
    count = cur.fetchone()[0]
    #print(count)
    if count == 0:
        cur.execute("INSERT INTO profiles (user_name, day, amount) VALUES('test_name', 0, 5)")
        conn.commit()
    
    cur.execute("Select * FROM profiles")
    user_info = cur.fetchone()
    conn.close()
    return user(*user_info)

class user:
    def __init__(self, id, name, day, amount):
        self.id = id
        self.name = name
        self.day:int = int(day)
        self.amount:int = int(amount)

class note:
    def __init__(self, id, question, answer, zone):
        self.id = id
        self.question = question
        self.answer = answer
        self.zone = zone
    def __str__(self):
        return f"q:{self.question} a:{self.answer}"
    def __repr__(self):
        return "note()"

def get_user_info()->user:
    conn = sqlite3.connect("Shoebox.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM profiles")

    return user(*cur.fetchone())

def update_user(profile:user):
    conn = sqlite3.connect("Shoebox.db")
    cur = conn.cursor()
    cur.execute("UPDATE profiles SET day = ? WHERE profiles.id = ?", (profile.day + 1, profile.id))
    conn.commit()
    conn.close()


def load_notes(user_info:user, zone:int)-> list[note]:
    """Load notes from a zone"""
    conn = sqlite3.connect("Shoebox.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM notes WHERE notes.zone = ? and notes.id IN (SELECT note_id FROM has_notes WHERE profile_id =?)", (zone, user_info.id))
    conn.commit()
    output = cur.fetchall()
    #print(output)
    return [note(*x) for x in output]
     
def move_note(note:note, zone:int):
    conn = sqlite3.connect("Shoebox.db")
    cur = conn.cursor()
    cur.execute("UPDATE notes SET ZONE = ? WHERE notes.id = ? ",(zone,note.id))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    main()