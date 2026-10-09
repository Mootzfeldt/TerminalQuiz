# Gjør dette kun for å fjerne velkomst meldingen fra pygame.
from os import environ
environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

import time
import random as r
from PIL import Image
from pygame import mixer
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import TextBox

# Spill musikk
mixer.init()
mixer.music.load("levisquiz.wav")
mixer.music.set_volume(0.3)
mixer.music.play(loops = -1, fade_ms = 5000)

# Randomizer seeden
r.seed(r.random())

# Farger til konsollen
c = {
    "PURPLE" : '\033[95m',
    "BLUE" : '\033[94m', 
    "CYAN" : '\033[96m', 
    "GREEN" : '\033[92m', 
    "YELLOW" : '\033[93m', 
    "RED" : '\033[91m', 
    "NOCOLOR" : '\033[0m'
}


# Innlasting av filer
questions = []
with open("questions.txt", "r", encoding="utf-8") as data:
    startpos = data.tell()
    lines = range(len(data.readlines()))
    data.seek(startpos)
    for i in lines:
        questions.append(data.readline())
        questions[i] = questions[i].split("|")

answers = []
with open("answers.txt", "r", encoding="utf-8") as data:
    startpos = data.tell()
    lines = range(len(data.readlines()))
    data.seek(startpos)
    for i in lines:
        answers.append(data.readline())
        answers[i] = answers[i].split("|")

graph_metadata = []
with open("graph_metadata.txt", "r", encoding="utf-8") as data:
    startpos = data.tell()
    lines = range(len(data.readlines()))
    data.seek(startpos)
    for i in lines:
        graph_metadata.append(data.readline())
        graph_metadata[i] = graph_metadata[i].split("|")

# Dictionary for globale verdier
vars = {
    "given_answers" : [],
    "question_amount" : 3,
    "current_question" : 0,
    "answer_set" : set(),
    "max_question_amount" : len(questions),
    "temp_answer" : 0,
    "random_question_seeds" : [],
    "correct_sound" : mixer.Sound("riktig.wav"),
    "wrong_sound" : mixer.Sound("feil.wav"),
    "widget_x" : None,
    "widget_func" : None,
    "widget_fig" : None,
    "widget_ax" : None
}

def intro():
    ''' Spør om navn til brukeren og gir en velkomst, samt antall spørsmål.
    Skrevet av meg selv.'''
    while True:
        username = str(input(c["NOCOLOR"] + "Hva heter du? " + c["PURPLE"])).upper()
        username_allowed = True
        for character in username:
            if not character.isalpha():
                username_allowed = False
        if not (len(username) < 2 or len(username) > 12) and username_allowed:
            break
        print('Navnet kan ikke brukes. Må være mellom 2 og 12 tegn og kun bokstaver.')
    print(c["NOCOLOR"] + 'Hei,' + c["PURPLE"], username)

    while True:
        try:
            vars["question_amount"] = int(input(c["NOCOLOR"] + "Hvor mange spørsmål vil du ha? Du kan velge mellom " + c["RED"] + "1" + c["NOCOLOR"] + " til " + c["GREEN"] + str(vars["max_question_amount"]) + c["NOCOLOR"] + ": "+ c["YELLOW"]))
            if vars["question_amount"] <= vars["max_question_amount"] and vars["question_amount"] > 0:
                break
        except:
            pass
    print()


def multiple_choice_question(question_number):
    ''' Dynamisk oppbygning av flervalgs oppgaver.
    Den viser bilde om spesifisert, samt graf.
    Skrevet av meg selv. '''
    print(c["NOCOLOR"] + str(questions[question_number][0]))
    answer = input("Velg svar alternativ: " + c["YELLOW"])
    try:
        answer = int(answer)
    except:
        print(c["NOCOLOR"] + "Skriv et av svar alternativene.")
        return False
    if answer >= 1 and answer <= 4:
        if str(answers[question_number][int(answer - 1) * 2]).strip() in vars["answer_set"]:
            print(c["GREEN"] + f"{str(answers[question_number][int(answer - 1) * 2]).strip()} er riktig svar!")
            vars["correct_sound"].play()
            vars["given_answers"][question_number][1] = answer
            return True
        else:
            print(c["RED"] + f"{str(answers[question_number][int(answer - 1) * 2]).strip()} er feil svar.")
            vars["wrong_sound"].play()
            vars["given_answers"][question_number][1] = answer
            return True


def update_widget(expression):
    ydata = eval(expression, {'np': np}, {'x': vars['x']})
    vars['func'].set_ydata(ydata)
    vars["widget_ax"].relim()
    vars["widget_ax"].autoscale_view()
    plt.draw()


def widget_question(question_number):
    vars["widget_fig"], vars["widget_ax"] = plt.subplots()
    vars["widget_fig"].subplots_adjust(bottom = 0.2)

    vars["x"] = np.arange(-10, 10, 0.001)
    vars["func"], = vars["widget_ax"].plot(vars["x"], np.zeros_like(vars["x"]), lw=2)

    axbox = vars["widget_fig"].add_axes((0.1, 0.05, 0.8, 0.075))
    text_box = TextBox(axbox, "Evaluate", textalignment = "center")
    text_box.on_submit(update_widget)
    text_box.set_val("x ** 2")

    plt.show()


def random_question(seed):
    '''Tilfeldig algebraisk oppgave, samme spørsmål blir stilt om
    og om igjen hvis eleven ikke skriver tall.
    Skrevet av meg selv.'''
    r.seed(vars["random_question_seeds"][seed])
    question_type = r.randint(1, 2)
    match question_type:
        case 1:
            print(c["NOCOLOR"] + str(questions[seed][0]), end = "")
            rand1, rand2 = r.randint(-100, 100), r.randint(-100, 100)
            print("x +", rand1, "=", rand2)
            vars["temp_answer"] = rand2 - rand1
        case 2:
            print(c["NOCOLOR"] + str(questions[seed][0]), end = "")
            rand1, rand2 = r.randint(-100, 100), r.randint(-100, 100)
            print("x -", rand1, "=", rand2)
            vars["temp_answer"] = rand2 + rand1

    answer = input("Velg svar alternativ: " + c["YELLOW"])
    try:
            answer = int(answer)
    except:
        print(c["NOCOLOR"] + "Skriv et av svar alternativene.")
        return False
    if answer == vars["temp_answer"]:
        print(c["GREEN"] + f"{answer} er riktig svar!")
        vars["correct_sound"].play()
        vars["given_answers"][seed][1] = answer
        return True
    else:
        print(c["RED"] + f"{answer} er feil svar.")
        vars["wrong_sound"].play()
        vars["given_answers"][seed][1] = answer
        return True


def init_questions_engine():
    ''' Starter spørsmålstillings løkken.
    Skrevet av meg selv.'''
    quiz_completed = False
    current_question = 0
    question_order = list(range(vars["question_amount"]))
    r.shuffle(question_order)
    while not quiz_completed:
        if questions[question_order[current_question]][1] == "multiple_choice":
            while not multiple_choice_question(question_order[current_question]):
                pass
            current_question += 1
        elif questions[question_order[current_question]][1] == "widget":
            while not widget_question(question_order[current_question]):
                pass
            current_question += 1
        elif questions[question_order[current_question]][1] == "random":
            while not random_question(question_order[current_question]):
                pass
            current_question += 1
        if vars["question_amount"] == current_question:
                print(c["CYAN"] + "Quizen er ferdig, bra jobba!" + c["NOCOLOR"])
                quiz_completed = True


def main():
    # Legger til fasiten i et set
    for question in answers:
        for i in range(len(question)):
            if question[i].strip() == "1":
                vars["answer_set"].add(question[i-1].strip())

    # Skaffer elevens navn
    intro()

    # Setter opp formatteringen til gitte svar og
    # Lager tabell med tilfeldige seeds for random_question
    for i in range(vars["question_amount"]):
        vars["given_answers"].append([f"Spørsmål {i + 1}", ""])
        vars["random_question_seeds"].append(r.random())

    # Starter quizen
    init_questions_engine()

    # Formatterer og lagrer svarene til eleven
    formatted = []
    i = 0
    for data in vars["given_answers"]:
        formatted.append(data)
        if questions[i][1] != "input" and questions[i][1] != "random":
            formatted[i][1] = str(answers[i][(int(data[1]) - 1) * 2]).strip()
        if len(vars["given_answers"]) > 9:
            if len(vars["given_answers"]) > 99:
                formatted[i] = str(formatted[i][0][:14]) + ". Ditt svar var:  " + str(formatted[i][1])
            else:
                formatted[i] = str(formatted[i][0][:13]) + ". Ditt svar var:  " + str(formatted[i][1])
        else:
            formatted[i] = str(formatted[i][0][:12]) + ". Ditt svar var:  " + str(formatted[i][1])
        i += 1
    with open("svar.txt", "w", encoding="utf-8") as output:
        for line in formatted:
            output.writelines(line + '\n')

    # Fader musikken og avslutter
    mixer.music.fadeout(2000)
    time.sleep(2)

main()