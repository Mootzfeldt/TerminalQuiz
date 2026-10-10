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


# Innlasting av questions
questions = []
ignore_lines = 3
with open("questions.txt", "r", encoding="utf-8") as data:
    startpos = data.tell()
    lines = range(len(data.readlines()))
    data.seek(startpos)
    for i in lines:
        questions.append(data.readline())
        questions[i] = questions[i].split("|")
# Fjerner forklarende tekst i questions.txt
for i in range(ignore_lines):
    questions.pop(0)
# Rengj;r teksten
for i in range(len(questions)):
    for j in range(len(questions[i])):
        questions[i][j] = questions[i][j].strip()

# Dictionary for globale verdier
vars = {
    "given_answers" : [],
    "question_amount" : 3,
    "current_question" : 0,
    "question_order" : None,
    "answer_set" : set(),
    "max_question_amount" : len(questions),
    "temp_answer" : 0,
    "answer_submitted" : False,
    "random_question_seeds" : [],
    "correct_sound" : mixer.Sound("riktig.wav"),
    "wrong_sound" : mixer.Sound("feil.wav"),
    "score" : 0,
    "widget_x" : None,
    "widget_func" : None,
    "widget_question_func" : None,
    "widget_fig" : None,
    "widget_ax" : None,
    "widget_title" : None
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


def correct_answer(answer, is_correct, question_number):
    if is_correct:
        vars["score"] += 1
        vars["correct_sound"].play()
        print(c["GREEN"] + f"{str(answer).strip()} er riktig svar!")
    else:
        vars["wrong_sound"].play()
        print(c["RED"] + f"{str(answer).strip()} er feil svar.")
    vars["given_answers"][question_number][1] = str(answer)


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
            
            correct_answer(answer, True, question_number)
            return True
        else:
            print(c["RED"] + f"{str(answers[question_number][int(answer - 1) * 2]).strip()} er feil svar.")

            vars["given_answers"][question_number][1] = answer
            return True


def update_widget(expression):
    ydata = eval(expression, {'x': vars["widget_x"]})
    vars['func'].set_ydata(ydata)
    vars["widget_ax"].relim()
    vars["widget_ax"].autoscale_view()

    if expression == questions[vars["question_order"][vars["current_question"]]][2]:
        correct_answer(expression, True, vars["current_question"])
        vars["widget_title"].set_text("Riktig svar!")
    else:
        correct_answer(expression, False, vars["current_question"])
        vars["widget_title"].set_text("Feil svar.")


    # DOESNT WORKK AAAAA
    vars["answer_submitted"] = True
    plt.draw()

    time.sleep(2)
    plt.close(vars["widget_fig"])


def widget_question(question_number):
    # Lager plotsa
    vars["widget_fig"], vars["widget_ax"] = plt.subplots()
    # Lager margin
    vars["widget_fig"].subplots_adjust(bottom = 0.2)

    # Henter data fra questions
    # Setter sp;rsml tittel
    vars["widget_title"] = vars["widget_ax"].set_title(questions[question_number][0])
    question_function = questions[question_number][2]

    vars["widget_x"] = np.arange(-10, 10, 0.001)
    # Lager et tomt graf objekt for a tegne elevens svar
    vars["func"], = vars["widget_ax"].plot(vars["widget_x"], np.zeros_like(vars["widget_x"]), lw=2)
    # Tegner graf som eleven skal matche
    vars["widget_question_func"] = vars["widget_ax"].plot(vars["widget_x"], eval(question_function, {'x': vars["widget_x"]}))
    
    
    axbox = vars["widget_fig"].add_axes((0.1, 0.05, 0.8, 0.075))
    text_box = TextBox(axbox, "Evaluate", textalignment = "center")
    text_box.on_submit(update_widget)
    #text_box.set_val("2*x")

    plt.show()


def random_question(question_number):
    '''Tilfeldig algebraisk oppgave, samme spørsmål blir stilt om
    og om igjen hvis eleven ikke skriver tall.
    Skrevet av meg selv.'''
    r.seed(vars["random_question_seeds"][question_number])
    question_type = r.randint(1, 2)
    match question_type:
        case 1:
            print(c["NOCOLOR"] + str(questions[question_number][0]), end = "")
            rand1, rand2 = r.randint(-100, 100), r.randint(-100, 100)
            print("x +", rand1, "=", rand2)
            vars["temp_answer"] = rand2 - rand1
        case 2:
            print(c["NOCOLOR"] + str(questions[question_number][0]), end = "")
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
        vars["given_answers"][question_number][1] = answer
        return True
    else:
        print(c["RED"] + f"{answer} er feil svar.")
        vars["wrong_sound"].play()
        vars["given_answers"][question_number][1] = answer
        return True


def init_questions_engine():
    ''' Starter spørsmålstillings løkken.
    Skrevet av meg selv.'''
    quiz_completed = False
    vars["question_order"] = list(range(vars["max_question_amount"]))
    r.shuffle(vars["question_order"])
    while len(vars["question_order"]) > vars["question_amount"]:
        vars["question_order"].pop()
    while not quiz_completed:
        if questions[vars["question_order"][vars["current_question"]]][1] == "multiple_choice":
            while not multiple_choice_question(vars["question_order"][vars["current_question"]]):
                pass
            vars["current_question"] += 1
        elif questions[vars["question_order"][vars["current_question"]]][1] == "widget":
            while not vars["answer_submitted"]:
                widget_question(vars["question_order"][vars["current_question"]])
            vars["current_question"] += 1
        elif questions[vars["question_order"][vars["current_question"]]][1] == "random":
            while not random_question(vars["question_order"][vars["current_question"]]):
                pass
            vars["current_question"] += 1
        if vars["question_amount"] == vars["current_question"]:
                print(c["CYAN"] + "Quizen er ferdig, bra jobba!" + c["NOCOLOR"])
                quiz_completed = True


def main():
    # Skaffer elevens navn
    intro()

    # Setter opp formatteringen til gitte svar og
    # Lager tabell med tilfeldige seeds for random_question
    for i in range(vars["question_amount"]):
        vars["given_answers"].append([f"Spørsmål {i + 1}", ""])
        vars["random_question_seeds"].append(r.random())

    # Starter quizen
    init_questions_engine()

    #with open("svar.txt", "w", encoding="utf-8") as output:
    #    for line in formatted:
    #        output.writelines(line + '\n')

    # Fader musikken og avslutter
    mixer.music.fadeout(2000)
    time.sleep(2)

main()