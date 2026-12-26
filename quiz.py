# Gjør dette for å fjerne velkomst meldingen fra pygame.
from os import environ
environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import time
import sys
import random as r
from PIL import Image
from pygame import mixer
import numpy as np
import plotext as plt
from rich.console import Console
from rich.table import Table

# Avspilling av musikk
mixer.init()
mixer.music.load("music.wav")
mixer.music.set_volume(0.2)
mixer.music.play(loops = -1, fade_ms = 5000)

# NYTT KONSEPT: Terminal graf
plt.add_theme("levis theme",
              canvas = "dark blue",                 # canvas background color
              text = ("orange", "dark blue"),       # axes, rulers, labels and legend pixel
              sequence = ["pink", "green", "pink"], # signal colors
              grid = "blue")                        # grid lines color

# Randomizer seeden
r.seed(r.random())

# Farger til konsollen
c = {
    "PURPLE" : "\033[95m",
    "BLUE" : "\033[94m", 
    "CYAN" : "\033[96m", 
    "GREEN" : "\033[92m", 
    "YELLOW" : "\033[93m", 
    "RED" : "\033[91m", 
    "NOCOLOR" : "\033[0m"
}

# Dictionary for globale verdier
vars = {
    "username" : None,
    "user_data" : [],
    "user_id" : None,
    "questions" : [],
    "life" : 3,
    "game_over" : False,
    "given_answers" : [],
    "current_question" : 0,
    "question_order" : None,
    "question_amount" : 0,
    "temp_answer" : 0,
    "answer_submitted" : False,
    "correct_answers" : [],
    "random_question_seeds" : [],
    "correct_sound" : mixer.Sound("correct.wav"),
    "wrong_sound" : mixer.Sound("incorrect.wav"),
    "score" : 0,
    "widget_fig" : None,
    "widget_x" : None,
    "plot_height" : None,
}


def load_files():
    ''' Laster inn data.csv inn i vars["user_data"] og spørsmålene fra questions.txt.
    Skrevet av: meg selv.'''

    try:
        with open("data.csv", "r", encoding="utf-8") as data:
            vars["user_data"] = data.readlines()
    except:
        pass

    # Fjerner header
    vars["user_data"].pop(0)
    for i in range(len(vars["user_data"])):
        vars["user_data"][i] = vars["user_data"][i].split(",") # type: ignore
        for j in range(len(vars["user_data"][i])):
            vars["user_data"][i][j] = vars["user_data"][i][j].strip() # type: ignore

    # Innlasting av spørsmål
    ignore_lines = 3
    with open("questions.txt", "r", encoding="utf-8") as data:
        startpos = data.tell()
        lines = range(len(data.readlines()))
        data.seek(startpos)
        for i in lines:
            vars["questions"].append(data.readline())
            vars["questions"][i] = vars["questions"][i].split("|")
    # Fjerner forklarende tekst i questions.txt
    for i in range(ignore_lines):
        vars["questions"].pop(0)
    # Rengjør teksten
    for i in range(len(vars["questions"])):
        for j in range(len(vars["questions"][i])):
            vars["questions"][i][j] = vars["questions"][i][j].strip()

    vars["question_amount"] = len(vars["questions"])


def intro():
    ''' Spør om navn til brukeren og gir en velkomst eller velkommen tilbake.
    Skrevet av: meg selv.'''

    vars["username"] = recursive_get_input(f"{c["NOCOLOR"]}Hva heter du? {c["PURPLE"]}", valid_name, "Navnet kan ikke brukes. Må være mellom 2 og 12 tegn og kun bokstaver.")

    _user_id = binary_search(vars["user_data"], vars["username"])
    if _user_id == -1:
        # Lager ny id
        vars["user_id"] = len(vars["user_data"])
        vars["user_data"].append([vars["username"].lower(), "0", "0", "0"])
        vars["user_data"].sort(key=lambda row: row[0].lower())
        vars["user_id"] = binary_search(vars["user_data"], vars["username"])
        print(f"{c["NOCOLOR"]}Hei,{c["PURPLE"]} {vars["username"]}{c["NOCOLOR"]}! Velkommen til{c["BLUE"]} L{c["GREEN"]}e{c["PURPLE"]}v{c["RED"]}i{c["YELLOW"]}s{c["NOCOLOR"]} Quiz! Du vil nå bli stilt en rekke matte spørsmål.")
    elif vars["username"].lower() == vars["user_data"][_user_id][0]:
        vars["user_id"] = _user_id
        print(f"{c["NOCOLOR"]}Hei,{c["PURPLE"]} {vars["username"]}{c["NOCOLOR"]}, velkommen tilbake til{c["BLUE"]} L{c["GREEN"]}e{c["PURPLE"]}v{c["RED"]}i{c["YELLOW"]}s{c["NOCOLOR"]} Quiz! Din rekord er{c["GREEN"]} {str(vars["user_data"][vars["user_id"]][1])}{c["NOCOLOR"]} poeng, greier du å slå det?")
    

def correct_answer(answer, is_correct, question_number):
    ''' Tar inn svaret, spørsmålnummeret og om svaret er riktig og gir tilbakemelding,
    trekker liv eller legger til poeng samt spiller av lydeffekt.
    Skrevet av: meg selv.'''
    if vars["questions"][vars["question_order"][vars["current_question"]]][1] != "random":
        vars["correct_answers"].append(vars["questions"][vars["question_order"][vars["current_question"]]][2])
    else:
        vars["correct_answers"].append(str(vars["temp_answer"]))
    if is_correct:
        vars["score"] += 1
        vars["correct_sound"].play()
        print(f"{c["GREEN"]}{str(answer).strip()} er riktig svar!")
    else:
        vars["wrong_sound"].play()
        vars["life"] -= 1
        if vars["life"] < 1:
            vars["game_over"] = True
            print(f"{c["RED"]}{str(answer).strip()}{c["NOCOLOR"]} er feil svar.{c["RED"]} Du mistet ditt siste liv.")
        else:
            print(f"{c["RED"]}{str(answer).strip()}{c["NOCOLOR"]} er feil svar.{c["RED"]} Du tapte et liv.")
    vars["given_answers"][vars["current_question"]][1] = str(answer)


def multiple_choice_question(question_number):
    ''' Dynamisk oppbygning av flervalgs oppgaver.
    Skrevet av: meg selv.'''
    print(c["NOCOLOR"] + str(vars["questions"][question_number][0]))
    choices = []
    for i in range(2, len(vars["questions"][question_number])):
        choices.append(vars["questions"][question_number][i])
    r.shuffle(choices)
    for i in range(len(choices)):
        print(f"{c["YELLOW"]}({i + 1}){c["NOCOLOR"]} {choices[i]} ", end="")
    print("")
    answer = input(f"Velg svar alternativ: {c["YELLOW"]}")
    try:
        answer = int(answer)
    except:
        print(f"{c["NOCOLOR"]}Skriv et av svar alternativene.")
        return False
    if answer >= 1 and answer <= 4:
        if choices[answer - 1] == vars["questions"][question_number][2]:
            correct_answer(choices[answer - 1], True, question_number)
            return True
        else:
            correct_answer(choices[answer - 1], False, question_number)
            return True


def update_widget(expression: str) -> bool:
    ''' Tegner grafen til funksjonen som er gitt av brukeren samt sjekker om det er riktig svar.
    Skrevet av: meg selv og KI fikset en del feil. '''

    # NYTT KONSEPT: Terminal graf
    if vars["answer_submitted"]:
        return False

    question = vars["questions"][vars["question_order"][vars["current_question"]]]
    correct_expression = question[2]

    try:
        ydata = [_evaluate_expression(expression, value) for value in vars["widget_x"]]
        correct_ydata = [_evaluate_expression(correct_expression, value) for value in vars["widget_x"]]
    except (SyntaxError, NameError, TypeError, ValueError, OverflowError):
        # Do not restore the graph cursor for invalid input.
        return False

    is_correct = np.allclose(ydata, correct_ydata, equal_nan=True)

    # Restore the graph cursor only after the expression has been evaluated
    # successfully. This keeps repeated invalid attempts out of the graph area.
    # The graph, question, blank line, and prompt occupy a fixed number of rows.
    # Using that layout is more reliable than relying on the terminal's saved
    # cursor position after input() has echoed an answer.
    rows_to_graph = vars["plot_height"] + 3
    print(f"\033[{rows_to_graph}A\033[1G", end="")
    signal = vars["widget_fig"].signal(vars["widget_x"], ydata).lines()

    vars["widget_fig"].interactive(False)
    vars["widget_fig"].draw(signal)
    sys.stdout.write(vars["widget_fig"].build().string())
    sys.stdout.flush()
    # Remove prompts and errors left by earlier invalid attempts.
    print("\033[1G\033[J" + c["NOCOLOR"] + question[0])

    vars["answer_submitted"] = True

    # Print feedback only after the graph has been completely redrawn.
    print()
    if is_correct:
        correct_answer(expression, True, vars["current_question"])
    else:
        correct_answer(expression, False, vars["current_question"])
    return True


def _evaluate_expression(expression: str, x_value: int) -> float:
    '''Unngar deling av 0 feil
    Skrevet av: KI'''
    try:
        return eval(expression, {"x": x_value})
    except ZeroDivisionError:
        return np.nan


def graph_question(question_number):
    ''' Stiller brukeren et spørsmål med matplotlib graf og widget.
    Skrevet av: meg selv, med litt hjelp fra KI.'''

    # NYTT KONSEPT: Terminal graf
    fig = plt.figure
    vars["widget_fig"] = fig

    fig.clear()
    fig.interactive(False)
    fig.theme("levis theme")

    fig.plot_size(40, 15)

    question_function = vars["questions"][question_number][2]
    # A terminal graph only has 40 columns, so thousands of samples add a lot
    # of work without improving the rendered result.
    vars["widget_x"] = list(np.linspace(-2, 20, 201))

    function_values = [_evaluate_expression(question_function, value) for value in vars["widget_x"]]

    signal = fig.signal(vars["widget_x"], function_values).lines()
    fig.draw(signal)
    fig.title(f"Spørsmål {vars["current_question"]+ 1}")
    fig.interactive(True)
    vars["plot_height"] = 15
    sys.stdout.write(fig.build().string())
    sys.stdout.flush()


def random_question(question_number):
    '''Tilfeldig algebraisk oppgave, samme spørsmål blir stilt om
    og om igjen hvis eleven ikke skriver tall. 
    Skrevet av: meg selv.'''
    r.seed(vars["random_question_seeds"][question_number])
    question_type = r.randint(1, 2)
    match question_type:
        case 1:
            print(c["NOCOLOR"] + str(vars["questions"][question_number][0]), end = "")
            rand1, rand2 = r.randint(0, 100), r.randint(0, 100)
            print(" x +", rand1, "=", rand2)
            vars["temp_answer"] = rand2 - rand1
        case 2:
            print(c["NOCOLOR"] + str(vars["questions"][question_number][0]), end = "")
            rand1, rand2 = r.randint(0, 100), r.randint(0, 100)
            print(" x -", rand1, "=", rand2)
            vars["temp_answer"] = rand2 + rand1

    answer = input("x = " + c["YELLOW"])
    try:
            answer = int(answer)
    except:
        print(f"{c["NOCOLOR"]}Skriv et av svar alternativene.")
        return False
    if answer == vars["temp_answer"]:
        correct_answer(answer, True, question_number)
        return True
    else:
        correct_answer(answer, False, question_number)
        return True


def questions_engine():
    ''' Starter spørsmålstillings løkken.
    Skrevet av meg selv.'''
    quiz_completed = False
    vars["question_order"] = list(range(vars["question_amount"]))
    r.shuffle(vars["question_order"])
    while not quiz_completed and not vars["game_over"]:
        print(f"{c["NOCOLOR"]}Spørsmål{c["GREEN"]} {vars["current_question"] + 1} {c["NOCOLOR"]}: ", end = "")
        print(f"(Du har{c["RED"]} {str(vars["life"])}{c["NOCOLOR"]} liv igjen.)")
        if vars["questions"][vars["question_order"][vars["current_question"]]][1] == "multiple_choice":
            while not multiple_choice_question(vars["question_order"][vars["current_question"]]):
                if vars["life"] < 1:
                    break
            vars["current_question"] += 1
        elif vars["questions"][vars["question_order"][vars["current_question"]]][1] == "widget":
            graph_question(vars["question_order"][vars["current_question"]])
            print(c["NOCOLOR"] + vars["questions"][vars["question_order"][vars["current_question"]]][0])
            print()
            _get_widget_answer(
                f"Skriv funksjonen: {c["YELLOW"]}",
                f"{c['RED']}Kunne ikke leses, husk å bruke python syntax. (eks: 2*x, ikke 2x){c['NOCOLOR']}",
            )
            vars["current_question"] += 1
            vars["answer_submitted"] = False
        elif vars["questions"][vars["question_order"][vars["current_question"]]][1] == "random":
            while not random_question(vars["question_order"][vars["current_question"]]):
                if vars["life"] < 1:
                    break
            vars["current_question"] += 1
        if vars["question_amount"] == vars["current_question"]:
                print(c["CYAN"] + "Quizen er ferdig, bra jobba!" + c["NOCOLOR"])
                quiz_completed = True


def binary_search(data, target):
    ''' Søker data for target streng med bineært søk.
    Skrevet av: meg selv.'''
    left = 0
    right = len(data) - 1
    target = target.lower()

    while left <= right:
        middle = (left + right) // 2
        current_value = data[middle][0].lower()

        if current_value == target:
            return middle
        elif current_value < target:
            left = middle + 1
        else:
            right = middle - 1

    return -1


def valid_name(string):
    ''' Sjekker om en streng oppfyller kravene for å bli brukt som et brukernavn
    Skrevet av: meg selv.'''
    if string.isalpha() and 2 <= len(string) <= 12:
        return string
    return False


def valid_question_number(string):
    try:
        number = int(string)
        if number < 0 or number > vars["current_question"]:
            return False
        elif number == 0:
            return 0
        return number
    except:
        return False


def valid_function(string):
    for letter in string:
        if letter.isalpha():
            if letter != "x":
                return False
        elif letter.isnumeric():
            continue
        elif letter in {"*", "/", "+", "-", ".", "(", ")"}:
            continue
        else:
            return False
    return string


def recursive_get_input(prompt, criteria_function, error = "Ugyldig input. Prøv igjen."):
    ''' Sjekker input mot et kriterie uten å bygge opp rekursive kall.
    Skrevet av: meg selv.'''
    while True:
        user_input = input(prompt)
        try:
            result = criteria_function(user_input)

            if result is False:
                raise ValueError

            return result
        except (ValueError, TypeError, SyntaxError):
            print(f"{c["RED"]}{error}{c["NOCOLOR"]}")


def _get_widget_answer(prompt, error):
    """Reads a widget answer while reusing one error line and one prompt line."""
    input_prompt = prompt

    while True:
        expression = input(input_prompt)
        if valid_function(expression) is not False and update_widget(expression):
            return

        # input() leaves the cursor on the line below the submitted answer.
        # Repaint the reserved error and prompt lines instead of appending output.
        sys.stdout.write(
            "\033[2A\r\033[2K"
            + error
            + "\033[1B\r\033[2K"
            + prompt
        )
        sys.stdout.flush()
        input_prompt = ""


def draw_leaderboard(data):
    ''' Lager en rich tabell med data. Enten hele leaderboardet eller kun en rad.
    Skrevet av: meg selv.'''

    # NYTT KONSEPT: Rich Tabeller
    console = Console()
    table = Table(title="Levis Quiz Leaderboard")

    table.add_column("Brukernavn", style="cyan", no_wrap=True)
    table.add_column("High Score", justify="center", style="yellow")
    table.add_column("Last Score", justify="center", style="green")
    table.add_column("Antall forsøk", justify="center", style="white")

    for row in data:
        table.add_row(row[0].capitalize(), row[1], row[2], row[3])

    console.print(table)


def main():
    # Laster inn spørsmålene og bruker data.
    load_files()

    # Får navnet til brukene hvis det er første forsøk, ellers velkommer de tilbake.
    intro()
    print("Du har " + c["RED"] + str(vars["life"]) + c["NOCOLOR"] + " liv og du mister et liv hver gang du svarer feil, hvor høy poengsum greier du å få?")
    time.sleep(2)
    
    # Setter opp formatteringen til gitte svar og
    # Lager tabell med tilfeldige seeds for random_question
    for i in range(vars["question_amount"]):
        vars["given_answers"].append([f"Spørsmål {i + 1}", ""])
        vars["random_question_seeds"].append(r.random())

    # Starter quizen
    questions_engine()

    # Lagrer poeng og gir tilbakemelding.
    score = vars["score"]
    print(f"{c["NOCOLOR"]}Du fikk totalt {c["GREEN"]}{score}{c["NOCOLOR"]} poeng!", end="")

    user = vars["user_data"][vars["user_id"]]
    high, last = int(user[1]), int(user[2])
    
    if score > high:
        print(f"{c["YELLOW"]} Det er en ny rekord! {c["NOCOLOR"]}Din forrige rekord var {high} poeng.")
        user[1] = str(score)
    elif score > last:
        print(f" Det er bedre enn ditt forrige forsøk hvor du fikk {last} poeng!")
    else:
        print()
        
    user[2] = str(score)
    user[3] = str(int(user[3]) + 1)

    # Lagrer resultatene
    with open("data.csv", "w", encoding="utf-8") as output:
            # Hopper over første linje
            output.write("Username, HighScore, LastScore, TimesPlayed \n")
            write_data = vars["user_data"]
            write_data.sort(key=lambda row: row[0].lower())
            for line in write_data:
                joined_line = ",".join(line)
                output.write(joined_line + "\n")

    # Spør om brukeren vil ha informasjon om leaderboard og spørsmål
    confirmation_set = set(["ja", "j", "yes","y", "1"])

    if str(input("Vil du se leaderboardet? ")).lower() in confirmation_set:
        while True:
            valg = recursive_get_input("Vil du se hele (1) eller sjekke en spesifikk bruker (2)? (0 for å avslutte) ", int)
            if valg == 0:
                break
            elif valg == 1:
                draw_leaderboard(vars["user_data"])
            elif valg == 2:
                selected_user = binary_search(vars["user_data"], str(input("Skriv navn på bruker for å se statestikk: ")).strip())
                if selected_user != -1:
                    draw_leaderboard([vars["user_data"][selected_user]])
                else:
                    print("Bruker ikke funnet.")

    if str(input("Vil du sjekke fasitten på et av spørsmålene? ")).lower() in confirmation_set:   
        while True:
            question_to_check = recursive_get_input("Skriv hvilket spørsmål vil du sjekke fasiten på: (0 for å avslutte) ", valid_question_number, "Ugyldig spørsmål nummer.")
            if question_to_check == 0: 
                break
            print("Svaret var: " + c["GREEN"] + vars["correct_answers"][question_to_check - 1] + c["NOCOLOR"])
    
    print("Takk for i dag.")

    if score > high:
        plt.gif("great.gif", loop = True)
    elif score > last:
        plt.gif("thumbs.gif", loop = True)
    else:
        plt.gif("bad.gif", loop = True)

    # Fader musikken og lukker programmet.
    mixer.music.fadeout(2000)
    time.sleep(2)

main()