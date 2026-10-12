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
from matplotlib.backend_bases import MouseEvent

# NYTT KONSEPT: Musikk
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
    "correct_sound" : mixer.Sound("riktig.wav"),
    "wrong_sound" : mixer.Sound("feil.wav"),
    "score" : 0,
    "widget_x" : None,
    "widget_func" : None,
    "widget_question_func" : None,
    "widget_fig" : None,
    "widget_ax" : None,
    "widget_title" : None,
    "current_textbox" : None,
    "widget_focus_timer" : None,
    "widget_close_timer" : None,
}

def load_files():
    # Laster inn tidligere data hvis det finnes:
    try:
        with open("data.csv", "r", encoding="utf-8") as data:
            vars["user_data"] = data.readlines()
    except:
        pass

    # Fjerner første rad, siden den bare er forklarende
    vars["user_data"].pop(0)
    # La til type: ignore for å fjerne en advarsel. (virket ikke som det lagde noe problemer) 
    for i in range(len(vars["user_data"])):
        vars["user_data"][i] = vars["user_data"][i].split(",") # type: ignore
        for j in range(len(vars["user_data"][i])):
            vars["user_data"][i][j] = vars["user_data"][i][j].strip() # type: ignore

    # Innlasting av questions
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
    # Rengj;r teksten
    for i in range(len(vars["questions"])):
        for j in range(len(vars["questions"][i])):
            vars["questions"][i][j] = vars["questions"][i][j].strip()

    vars["question_amount"] = len(vars["questions"])

def intro():
    ''' Spør om navn til brukeren og gir en velkomst, samt antall spørsmål.
    Skrevet av: meg selv.'''
    while True:
        vars["username"] = str(input(c["NOCOLOR"] + "Hva heter du? " + c["PURPLE"]))
        username_allowed = True
        for character in vars["username"]:
            if not character.isalpha():
                username_allowed = False
        if not (len(vars["username"]) < 2 or len(vars["username"]) > 11) and username_allowed:
            break
        print('Navnet kan ikke brukes. Må være mellom 2 og 12 tegn og kun bokstaver.')

    _user_id = binary_search(vars["user_data"], vars["username"])
    if _user_id == -1:
        # Lager ny id
        vars["user_id"] = len(vars["user_data"])
        vars["user_data"].append([vars["username"].lower(), "0", "0", "0"])
        vars["user_data"].sort(key=lambda row: row[0].lower())
        vars["user_id"] = binary_search(vars["user_data"], vars["username"])
        print(c["NOCOLOR"] + 'Hei,' + c["PURPLE"], vars["username"] + c["NOCOLOR"] + "! Velkommen til " + c["BLUE"] 
                + "L" + c["GREEN"] + "e" + c["PURPLE"] + "v" + c["RED"] + "i" + c["YELLOW"] + "s" 
                + c["NOCOLOR"] + " Quiz! Du vil nå bli stilt en rekke matte spørsmål.")
    elif vars["username"].lower() == vars["user_data"][_user_id][0]:
        vars["user_id"] = _user_id
        print(c["NOCOLOR"] + 'Hei, ' + c["PURPLE"] + vars["username"] + c["NOCOLOR"] + 
              ", velkommen tilbake til " + c["BLUE"] + "L" + c["GREEN"] + "e" + c["PURPLE"] 
              + "v" + c["RED"] + "i" + c["YELLOW"] + "s" + c["NOCOLOR"] + " Quiz! Din rekord er " 
              + c["GREEN"] + str(vars["user_data"][vars["user_id"]][1]) + c["NOCOLOR"] + " poeng, greier du å slå det?")
    


def correct_answer(answer, is_correct, question_number):
    ''' Tar inn svaret, spørsmålnummeret og om svaret er riktig og gir tilbakemelding,
    trekker liv eller legger til poeng samt spiller av lydeffekt
    Skrevet av: meg selv.'''
    if vars["questions"][vars["question_order"][vars["current_question"]]][1] != "random":
        vars["correct_answers"].append(vars["questions"][vars["question_order"][vars["current_question"]]][2])
    else:
        vars["correct_answers"].append(str(vars["temp_answer"]))
    if is_correct:
        vars["score"] += 1
        # NYTT KONSEPT: Lydeffekt
        vars["correct_sound"].play()
        print(c["GREEN"] + f"{str(answer).strip()} er riktig svar!")
    else:
        # NYTT KONSEPT: Lydeffekt
        vars["wrong_sound"].play()
        vars["life"] -= 1
        if vars["life"] < 1:
            vars["game_over"] = True
            print(c["RED"] + f"{str(answer).strip()}" + c["NOCOLOR"] + " er feil svar." + c["RED"] + " Du mistet ditt siste liv.")
        else:
            print(c["RED"] + f"{str(answer).strip()}" + c["NOCOLOR"] + " er feil svar." + c["RED"] + " Du tapte et liv.")
    vars["given_answers"][vars["current_question"]][1] = str(answer)


def multiple_choice_question(question_number):
    ''' Dynamisk oppbygning av flervalgs oppgaver.
    Den viser bilde om spesifisert, samt graf.
    Skrevet av: meg selv.'''
    print(c["NOCOLOR"] + str(vars["questions"][question_number][0]))
    choices = []
    for i in range(2, len(vars["questions"][question_number])):
        choices.append(vars["questions"][question_number][i])
    r.shuffle(choices)
    for i in range(len(choices)):
        print(c["YELLOW"] + f"({i + 1})" + c["NOCOLOR"] + f" {choices[i]} ", end="")
    print("")
    answer = input("Velg svar alternativ: " + c["YELLOW"])
    try:
        answer = int(answer)
    except:
        print(c["NOCOLOR"] + "Skriv et av svar alternativene.")
        return False
    if answer >= 1 and answer <= 4:
        if choices[answer - 1] == vars["questions"][question_number][2]:
            correct_answer(choices[answer - 1], True, question_number)
            return True
        else:
            correct_answer(choices[answer - 1], False, question_number)
            return True


def update_widget(expression):
    ''' Tegner grafen til funksjonen som er skrevet inn i tekstboksen samt sjekker om det er riktig svar.
    Skrevet av: meg selv og KI fikset noen feil. '''
    if vars["answer_submitted"]:
        return

    correct_expression = vars["questions"][vars["question_order"][vars["current_question"]]][2]
    figure = vars["widget_fig"]

    try:
        ydata = eval(expression, {'x': vars["widget_x"]})
        correct_ydata = eval(correct_expression, {'x': vars["widget_x"]})
        vars["widget_func"].set_ydata(ydata)
        vars["widget_ax"].relim()
        vars["widget_ax"].autoscale_view()
    
        # Sjekker om funksjonsverdiene til elevens funksjon og fasiten er like
        if np.allclose(ydata, correct_ydata):
            correct_answer(expression, True, vars["current_question"])
            vars["widget_title"].set_text("Riktig svar!")
        else:
            correct_answer(expression, False, vars["current_question"])
            vars["widget_title"].set_text("Feil svar.")

        vars["answer_submitted"] = True
        figure.canvas.draw()
        if vars["widget_focus_timer"] is not None:
            vars["widget_focus_timer"].stop()

        def close_figure():
            if plt.fignum_exists(figure.number):
                plt.close(figure)
            vars["widget_close_timer"] = None

        close_timer = figure.canvas.new_timer(interval=1500)
        close_timer.single_shot = True
        close_timer.add_callback(close_figure)
        vars["widget_close_timer"] = close_timer
        close_timer.start()
    except:
        print("Kunne ikke leses, husk å bruke python syntax. (eks: 2*x, ikke 2x)")
    

def widget_question(question_number):
    ''' Stiller brukeren et spørsmål med matplotlib graf og widget.
    Skrevet av: meg selv og KI skrev vindu fokuserings biten.'''

    vars["widget_fig"], vars["widget_ax"] = plt.subplots()
    figure = vars["widget_fig"]
    # Lager margin
    vars["widget_fig"].subplots_adjust(bottom = 0.3)

    # Henter data fra questions og setter tittel
    vars["widget_title"] = vars["widget_ax"].set_title(vars["questions"][question_number][0])
    question_function = vars["questions"][question_number][2]

    vars["widget_x"] = np.arange(-10, 10, 0.001)
    # Lager et tomt graf objekt for a tegne elevens svar
    vars["widget_func"], = vars["widget_ax"].plot(vars["widget_x"], np.zeros_like(vars["widget_x"]), lw=2)
    # Tegner graf som eleven skal matche
    vars["widget_question_func"] = vars["widget_ax"].plot(vars["widget_x"], eval(question_function, {'x': vars["widget_x"]}))
    
    axbox = vars["widget_fig"].add_axes((0.1, 0.05, 0.8, 0.075))
    text_box = TextBox(axbox, "Evaluate", textalignment = "center")
    text_box.on_submit(update_widget)

    # Fokuserer tekstboksen slik at man kan skrive med engang uten å klikke på vinduet. (skrevet av KI)
    def focus_textbox():
        if not plt.fignum_exists(figure.number):
            return

        manager = figure.canvas.manager
        window = getattr(manager, 'window', None)
        if window:
            canvas_widget = figure.canvas.get_tk_widget() # type: ignore
            window.deiconify()
            window.lift()
            window.attributes('-topmost', True)
            window.attributes('-topmost', False)
            window.update_idletasks()
            window.focus_set()
            window.focus_force()
            window.tk.call('raise', window._w)
            canvas_widget.focus_set()
            canvas_widget.focus_force()
            tk_focus_force = getattr(canvas_widget, 'tk_focus_force', None)
            if tk_focus_force:
                tk_focus_force()
            canvas_widget.event_generate(
                '<ButtonPress-1>',
                x=canvas_widget.winfo_width() // 2,
                y=canvas_widget.winfo_height() - 40,
            )
            canvas_widget.event_generate(
                '<ButtonRelease-1>',
                x=canvas_widget.winfo_width() // 2,
                y=canvas_widget.winfo_height() - 40,
            )
        
        # begin_typing() only captures key events; the synthetic click also
        # activates the textbox and places the cursor in it.
        bbox = axbox.get_window_extent()
        mid_x = bbox.x0 + (bbox.width / 2)
        mid_y = bbox.y0 + (bbox.height / 2)
        event = MouseEvent('button_press_event', figure.canvas, mid_x, mid_y) # type: ignore
        event.inaxes = axbox
        click_method = getattr(text_box, '_click', None)
        if click_method:
            click_method(event)

    vars["current_textbox"] = text_box

    plt.show(block=False)
    figure.canvas.draw()

    # Start the focus timer after the window has been shown so the backend
    # can deliver the callback while the figure-scoped event loop is running.
    timer = figure.canvas.new_timer(interval=100)
    timer.single_shot = True
    timer.add_callback(focus_textbox)
    vars["widget_focus_timer"] = timer
    timer.start()

    while plt.fignum_exists(figure.number):
        plt.pause(0.05)


def random_question(question_number):
    '''Tilfeldig algebraisk oppgave, samme spørsmål blir stilt om
    og om igjen hvis eleven ikke skriver tall. Skrevet av meg selv.'''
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
        print(c["NOCOLOR"] + "Skriv et av svar alternativene.")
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
        print(c["NOCOLOR"] + "Spørsmål" + c["GREEN"] + f" {vars['current_question'] + 1}" + c["NOCOLOR"] + ": ", end = "")
        print("(Du har " + c["RED"] + str(vars['life']) + c["NOCOLOR"] + " liv igjen.)")
        if vars["questions"][vars["question_order"][vars["current_question"]]][1] == "multiple_choice":
            while not multiple_choice_question(vars["question_order"][vars["current_question"]]):
                if vars["life"] < 1:
                    break
            vars["current_question"] += 1
        elif vars["questions"][vars["question_order"][vars["current_question"]]][1] == "widget":
            while not vars["answer_submitted"]:
                if vars["life"] < 1:
                    break
                widget_question(vars["question_order"][vars["current_question"]])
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

    print(c["NOCOLOR"] + "Du fikk totalt " + c["GREEN"] + str(vars["score"]) + c["NOCOLOR"] + " poeng!", end = '')
    if len(vars["user_data"]) > vars["user_id"]:
        if int(vars["user_data"][vars["user_id"]][2]) != 0:
            if vars["score"] > int(vars["user_data"][vars["user_id"]][2]):
                if vars["score"] > int(vars["user_data"][vars["user_id"]][1]):
                    print(c["YELLOW"] + " Det er en ny rekord! " + c["NOCOLOR"] + f"Din forrige rekord var {vars["user_data"][vars["user_id"]][1]} poeng.")
                    vars["user_data"][vars["user_id"]][1] = str(vars["score"])
                    vars["user_data"][vars["user_id"]][2] = str(vars["score"])
                else:
                    print(f" Det er bedre enn ditt forrige forsøk hvor du fikk {vars["user_data"][vars["user_id"]][1]} poeng!")
                    vars["user_data"][vars["user_id"]][2] = str(vars["score"])
            else:
                print()
                vars["user_data"][vars["user_id"]][2] = str(vars["score"])
        else:
            print()
            vars["user_data"][vars["user_id"]][1] = str(vars["score"])
            vars["user_data"][vars["user_id"]][2] = str(vars["score"])
    else:
        print()
    vars["user_data"][vars["user_id"]][3] = str(int(vars["user_data"][vars["user_id"]][3]) + 1)

    confirmation_set = set(["ja", "j", "yes","y", "1"])

    if str(input("Vil du se leaderboardet? ")).lower() in confirmation_set:
        while True:
            try:
                valg = int(input("Vil du se hele (1) eller sjekke en spesifikk bruker (2)? (0 for å avslutte) ")) 
                if valg == 0:
                    break
                elif valg == 1:
                    print("| Brukernavn  | High Score | Forrige forsøk | Antall forsøk |")
                    for line in vars["user_data"]:
                        print(f"| {line[0].capitalize():<12}|{line[1]:^12}|{line[2]:^16}|{line[3]:^15}|")
                elif valg == 2:
                    selected_user = binary_search(vars["user_data"], str(input("Skriv navn på bruker for å se statestikk: ")).strip())
                    if selected_user != -1:
                        print("| Brukernavn  | High Score | Forrige forsøk | Antall forsøk |")
                        print(f"| {vars["user_data"][selected_user][0].capitalize():<12}|{vars["user_data"][selected_user][1]:^12}|{vars["user_data"][selected_user][2]:^16}|{vars["user_data"][selected_user][3]:^15}|")
                    else:
                        print("Bruker ikke funnet.")
                else:
                    pass
            except:
                pass
    
    if str(input("Vil du sjekke fasitten på et av spørsmålene? ")).lower() in confirmation_set:   
        while True:
            try:
                question_to_check = int(input("Skriv hvilket spørsmål vil du sjekke fasiten på: (0 for å avslutte) "))
                if question_to_check == 0: 
                    break
                print("Svaret var: " + c["GREEN"] + vars["correct_answers"][question_to_check - 1] + c["NOCOLOR"])
                
            except:
                pass

    with open("data.csv", "w", encoding="utf-8") as output:
        # Hopper over første linje
        output.write("Username, HighScore, LastScore, TimesPlayed \n")
        write_data = vars["user_data"]
        write_data.sort(key=lambda row: row[0].lower())
        for line in write_data:
            joined_line = ",".join(line)
            output.write(joined_line + "\n")
    
    print("Takk for i dag.")

    # Fader musikken og avslutter
    mixer.music.fadeout(2000)
    time.sleep(2)

main()