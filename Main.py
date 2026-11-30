import os
import argparse # use later
import random
SHOEBOX_PATH = "./Shoebox/"
SHOEBOX_FILES = ("inbox","level_1","level_2","level_3","level_4","level_5","level_6","level_7","outbox")
PROFILE_PATH = "./Profile/"
Pattern = ((2, 1), (3, 1), (2, 1), (4, 1), (2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (5, 1), (4, 2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (4, 1), (2, 1), (3, 1), (2, 1), (6, 1), (2, 1), (3, 1), (2, 1), (5, 1), (4, 2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (4, 1), (2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (5, 1), (4, 2, 1), (3, 1), (2, 1), 1, (2, 1), (3, 1), (2, 1), (4, 1), (2, 1), (3, 1), (2, 1), (7, 1), (2, 1), (3, 1), (6, 1), (5, 1), (4, 2, 1), (3, 1), (2, 1), 1)


def main():
    validate_shoebox()
    validate_profile()
    parser = argparse.ArgumentParser()
    parser.add_argument("-a","--add", nargs = 2, dest="cue_card",metavar=("question","answer"), help = "Adds a Cue card to your inbox")
    parser.add_argument("-l","--look", action= "store_true")
    parser.add_argument("-d","--daily",action="store_true")
    args = parser.parse_args()
    if args.cue_card:
        add_note(Q=args.cue_card[0], A=args.cue_card[1])
    if args.look:
        look_notes()
    if args.daily:
        daily_spaced_rep()


def add_note(Q,A):
    """Adds a cue card to the inbox as a question/answer pair"""
    try:
        with open(SHOEBOX_PATH + SHOEBOX_FILES[0],"a") as file:
            print(f"{Q}, {A}", file=file)
            print("Cuecard has been added with")
    except FileNotFoundError:
        print("Error, Inbox file not found")
        exit(1)


def look_notes():
    """Prints out a list of all questions and answers for each area"""
    #TODO, Parse these files as csv files properly.
    #TODO, Paree questions with LeTeX.
    for file in SHOEBOX_FILES:
        print(file)
        with open(SHOEBOX_PATH + file, "r") as notes:
            for note in notes.readlines():
                question,answer = note.strip().split(",")
                print(f"   Question:{question}| Answer:{answer}")

def delete_note():
    pass

def daily_spaced_rep():
    notes = {1:[],2:[],3:[],4:[],5:[],6:[],7:[]}
    # TODO : move pattern info into main programt
    # TODO : Simplify daily patern of Leitner Box
    # grab user info
    profile:user = get_user_info()
    # load notes from files into program:
    load_notes(notes)
    # move an amount of files from inbox to level 1 based on setting. Randomly?
    # TODO: Remove notes from inboxF
    with open(SHOEBOX_PATH + "inbox", "r") as file:
        inbox = file.readlines()
        random.shuffle(inbox)
    # Warn user if there is not enough flashcards to use.
        if len(inbox) < profile.amount:
            print("Error: Not enough notes in inbox.")
            exit(2)
        for i in range(profile.amount): 
            t_note = note(*inbox[i].strip().split(', '))
            notes[1].append(t_note)
    # find which levels to study on based on the day.
    levels = Pattern[(profile.day - 1) % len(Pattern)]
    # for each level;
    for level in levels:
        while len(notes[level]) > 0:
        # pick a question at random.
            random.shuffle(notes[level])
            # show the question to the user
            print(notes[level][0].question)
            # wait untill the user wants to see the answer
            input("press any key to show the answer.")
            # show the answer
            print(notes[level[0].answer])
            # ask if they got this correct
            user_input = input("Did you get this correct? y/N")
            # if they did, move to the next level
            if user_input.lower() in ("y","yes","yep"):
                if level != 7:
                    notes[level+1].append(notes[level][0])
                else:
                    with open(SHOEBOX_PATH+"outbox",'a') as file:
                        print(notes[7][0].question + ", "+ notes[7][0].answer, file=file)
                notes[level][0].pop()
            # if not, move back to level one
            else:
                if level != 1:
                    notes[1].append(notes[level][0])
                    notes[level][0].pop()
        # Write notes back into files:
        for level in SHOEBOX_FILES[1:-1]:
            with open(SHOEBOX_PATH+level, "w") as file:
                for cuecard in notes[int(level[-1])]:
                    print(cuecard.question + ", "+ cuecard.answer, file=file)
        # Update user's day count
        with open(PROFILE_PATH+"User", "r") as file:
            temp = file.readlines
            for line in temp:
                k,v = line.strip().split(": ")
                if k == "day":
                    v = int(v) + 1
        with open(PROFILE_PATH+"User", "w") as file:
            for line in temp:
                print(line,file= file)

def validate_shoebox():
    """Validates files for the shoebox if they don't exist"""
    dir_list = os.listdir(SHOEBOX_PATH)
    for file in SHOEBOX_FILES:
        if (file not in dir_list) and SHOEBOX_PATH != "./":
            with open(SHOEBOX_PATH + file,"w") as _:pass

def validate_profile():
    """ Validates files for the user's profile if they dont exist"""
    dir_list = os.listdir(PROFILE_PATH)
    # if profile is empty
    if not dir_list:
        try:
            with open(PROFILE_PATH+"User","w") as file:
                # name: Default - anon
                print("Name: anon",file= file)
                # day : Default - 1
                print("Day: 1", file= file)
                # pattern:
                pattern = ((2,1),#1
                           (3,1),
                           (2,1),
                           (4,1),
                           (2,1),
                           (3,1),
                           (2,1),
                           (1), #8
                           (2,1),
                           (3,1),
                           (2,1),
                           (5,1),
                           (4,2,1),
                           (3,1),
                           (2,1),
                           (1), #16
                           (2,1),
                           (3,1),
                           (2,1),
                           (4,1),
                           (2,1),
                           (3,1),
                           (2,1),
                           (6,1),
                           (2,1),
                           (3,1),
                           (2,1),
                           (5,1),
                           (4,2,1),
                           (3,1),
                           (2,1),
                           (1), #32
                           (2,1),
                           (3,1),
                           (2,1),
                           (4,1),
                           (2,1),
                           (3,1),
                           (2,1),
                           (1), #40
                           (2,1),
                           (3,1),
                           (2,1),
                           (5,1),
                           (4,2,1),
                           (3,1),
                           (2,1),
                           (1), #48
                           (2,1),
                           (3,1),
                           (2,1),
                           (4,1),
                           (2,1),
                           (3,1),
                           (2,1),
                           (7,1),#56
                           (2,1),
                           (3,1),
                           (6,1),
                           (5,1),
                           (4,2,1),
                           (3,1),
                           (2,1),
                           (1), #64
                           )
                print("Pattern: "+ str(pattern), file=file)
                # amount: Default - 5
                print("Amount: 5",file=file)
        except FileNotFoundError:
            print("Error, file not found")
            exit(1)

class user:
    def __init__(self, name, day, amount):
        self.name = name
        self.day:int = int(day)
        self.amount:int = int(amount)

class note:
    def __init__(self, question, answer):
        self.question = question
        self.answer = answer
    def __str__(self):
        return f"q:{self.question} a:{self.answer}"
    def __repr__(self):
        return "note()"

def get_user_info()->user:
    with open(PROFILE_PATH+"User", "r") as file:
        profile = {}
        for line in file.readlines():
            a,b = line.strip().split(": ")
            profile[a] = b
    return user(*profile.values())

def load_notes(notes):
    for file in SHOEBOX_FILES[1:-1]:
        with open(SHOEBOX_PATH + file,'r') as level:
            for i in level.readlines():
                q,a = i.strip().split(', ')
                notes[int(file[-1])].append(note(q, a))
    print(notes)

def move_note(note, location):pass

if __name__ == "__main__":
    main()