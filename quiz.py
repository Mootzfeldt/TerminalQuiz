# Gjør dette kun for å fjerne velkomst meldingen fra pygame.
from os import environ
environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

import time
import numpy as np
import matplotlib.pyplot as plt
import random as r
from PIL import Image
from pygame import mixer

# Spill musikk
mixer.init()
mixer.music.load("levisquiz.wav")
mixer.music.set_volume(0.3)
mixer.music.play(-1)
# Last inn lydeffekter
correct_sound = mixer.Sound("riktig.wav")
wrong_sound = mixer.Sound("feil.wav")

# Randomizer seeden
r.seed(r.random())

# Farger til konsollen
colors = [["PURPLE", '\033[95m'], ["BLUE", '\033[94m'], ["CYAN", '\033[96m'], ["GREEN", '\033[92m'], 
          ["YELLOW", '\033[93m'], ["RED", '\033[91m'], ["NOCOLOR", '\033[0m']]
c = dict(colors)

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
    "answer_set" : set(),
    "max_question_amount" : len(questions),
    "temp_answer" : 0,
    "random_question_seeds" : []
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


def show_image(filnavn):
    ''' Initialiserer matplot image.
    Skrevet av meg selv.'''
    img = Image.open(filnavn)
    img.show()


def plot_graf(x, y, xlabel, ylabel, title):
    ''' Plotter en graf med x verdier, 
    y verdier, xlabel for tekst vedsiden av x aksen, 
    ylabel for tekst vedsiden av y aksen, 
    title for tekst over grafen og 
    windowtitle for tekst i tittelen til vinduet. 
    Skrevet av meg selv.'''
    fig, ax = plt.subplots()
    fig.canvas.manager.set_window_title(title)
    ax.grid(True)
    ax.plot(x, y)
    ax.set(xlabel=xlabel, ylabel=ylabel, title=title)
    plt.ion()
    plt.show()


def multiple_choice_question(question_number):
    ''' Dynamisk oppbygning av flervalgs oppgaver.
    Den viser bilde om spesifisert, samt graf.
    Skrevet av meg selv. '''
    print(c["NOCOLOR"] + str(questions[question_number][0]))
    # Vis bilde hvis et bilde er gitt
    if questions[question_number][2] != "noimg":
        show_image(questions[question_number][2])
    # Vis graf hvis eksisterer
    if questions[question_number][3] != "nograph":
        try:
            with open(f"graph{questions[question_number][3]}.txt", "r", encoding="utf-8") as graph_file:
                # Denne syntaxen fant jeg på nettet og syntes den var artig i denne situasjonen.
                graph = [[float(value) for value in line.strip().split("|")]
                         for line in graph_file if line.strip()]
        except:
            print("Greide ikke å åpne spørsmåls filen")
        graph_x = graph[0]
        graph_y = graph[1]
        plot_graf(graph_x, graph_y, graph_metadata[question_number][1], graph_metadata[question_number][2], graph_metadata[question_number][3])
    for j in range(len(answers[question_number]) // 2):
        if str(answers[question_number][j+1]) != "":
            print(f"  ({j+1}) ", end='')
            print(answers[question_number][j * 2], end='')
    print("")
    answer = input("Velg svar alternativ: " + c["YELLOW"])
    if questions[question_number][3] != "nograph":
        plt.close()
    try:
        answer = int(answer)
    except:
        print(c["NOCOLOR"] + "Skriv et av svar alternativene.")
        return False
    if answer >= 1 and answer <= 4:
        if str(answers[question_number][int(answer - 1) * 2]).strip() in vars["answer_set"]:
            print(c["GREEN"] + f"{str(answers[question_number][int(answer - 1) * 2]).strip()} er riktig svar!")
            correct_sound.play()
            vars["given_answers"][question_number][1] = answer
            return True
        else:
            print(c["RED"] + f"{str(answers[question_number][int(answer - 1) * 2]).strip()} er feil svar.")
            wrong_sound.play()
            vars["given_answers"][question_number][1] = answer
            return True


def input_question (question_number):
    '''Dynamisk oppbygning av fri tekst oppgaver.
    Lager en graf med gitte verdier.
    Skrevet av meg selv.'''
    print(c["NOCOLOR"] + str(questions[question_number][0]))
    y_values = []
    x_values = range(int(questions[question_number][3]), int(questions[question_number][3]) + int(questions[question_number][2]))
    for i in range(int(questions[question_number][2])):
        while True:
            try:
               y_values.append(float(input(c["NOCOLOR"] + answers[question_number][i]  + c["YELLOW"])))
               break
            except:
                pass
    plot_graf(x_values, y_values,"x verdier", "y verdier", f"Oppgave {question_number + 1}")
    vars["given_answers"][question_number][1] = str(y_values)
    input(c["NOCOLOR"] + "Dette er grafen gitt av verdiene du ga, med rette streker i mellom. Gir grafen mening? Trykk enter for å gå videre" + c["YELLOW"])
    return True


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
        correct_sound.play()
        vars["given_answers"][seed][1] = answer
        return True
    else:
        print(c["RED"] + f"{answer} er feil svar.")
        wrong_sound.play()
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
        elif questions[question_order[current_question]][1] == "input":
            while not input_question(question_order[current_question]):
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