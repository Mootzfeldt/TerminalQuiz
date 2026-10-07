import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

# Farger til konsollen
class c:
    PURPLE = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    NOCOLOR = '\033[0m'

# Innlasting av filer
questions = np.loadtxt("questions.txt", dtype = 'str', delimiter = "|", usecols = (0, 1, 2, 3), encoding="utf-8")
answers = np.loadtxt("answers.txt", dtype = 'str', delimiter = "|", encoding="utf-8")
graph_metadata = np.loadtxt("graph_metadata.txt", dtype = 'str', delimiter = "|", usecols = (0, 1, 2, 3), encoding="utf-8")

answer_set = set()
for question in answers:
    for i in range(len(question)):
        if question[i].strip() == "1":
            answer_set.add(question[i-1].strip())

given_answers = []
for i in range(len(questions)):
    given_answers.append([f"Spørsmål {i + 1}", ""])


def intro():
    ''' Spør om navn til brukeren og gir en velkomst.
    Skrevet av meg selv.'''
    while (True):
        username = str(input(c.NOCOLOR + "Hva heter du? " + c.PURPLE)).upper()
        username_allowed = True
        for character in username:
            if not character.isalpha():
                username_allowed = False
        if not (len(username) < 2 or len(username) > 12) and username_allowed:
            break
        print('Navnet kan ikke brukes. Må være mellom 2 og 12 tegn og kun bokstaver.')

    print(c.NOCOLOR + 'Hei,' + c.PURPLE, username)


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
    print(c.NOCOLOR + str(questions[question_number][0]))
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
    svar = input("Velg svar alternativ: " + c.YELLOW)
    if questions[question_number][3] != "nograph":
        plt.close()
    try:
        svar = int(svar)
    except:
        print(c.NOCOLOR + "Skriv et av svar alternativene.")
        return False
    if svar >= 1 and svar <= 4:
        if str(answers[question_number][int(svar - 1) * 2]).strip() in answer_set:
            print(c.GREEN + f"{str(answers[question_number][int(svar - 1) * 2]).strip()} er riktig svar!")
            given_answers[question_number][1] = svar
            return True
        else:
            print(c.RED + f"{str(answers[question_number][int(svar - 1) * 2]).strip()} er feil svar.")
            given_answers[question_number][1] = svar
            return True


def input_question (question_number):
    '''Dynamisk oppbygning av fri tekst oppgaver.
    Lager en graf med gitte verdier.
    Skrevet av meg selv.'''
    print(c.NOCOLOR + str(questions[question_number][0]))
    y_values = []
    x_values = range(int(questions[question_number][3]), int(questions[question_number][3]) + int(questions[question_number][2]))
    for i in range(int(questions[question_number][2])):
        while True:
            try:
               y_values.append(float(input(c.NOCOLOR + answers[question_number][i]  + c.YELLOW)))
               break
            except:
                pass
    plot_graf(x_values, y_values,"x verdier", "y verdier", f"Oppgave {question_number + 1}")
    given_answers[question_number][1] = str(y_values)
    input(c.NOCOLOR + "Dette er grafen gitt av verdiene du ga, med rette streker i mellom. Gir grafen mening? Trykk enter for å gå videre" + c.YELLOW)
    return True


def init_questions_engine():
    ''' Starter spørsmålstillings løkken.
    Skrevet av meg selv.'''
    quiz_completed = False
    current_question = 0
    while not quiz_completed:
        if questions[current_question][1] == "multiple_choice":
            while not multiple_choice_question(current_question):
                pass
            current_question += 1
        if questions[current_question][1] == "input":
            while not input_question(current_question):
                pass
            current_question += 1
        if len(questions) == current_question:
                print(c.CYAN + "Quizen er ferdig, bra jobba!" + c.NOCOLOR)
                quiz_completed = True


def main():
    # Skaffer elevens navn
    intro()
    # Starter quizen
    init_questions_engine()

    # Formatterer og lagrer svarene til eleven
    formatted = []
    i = 0
    for data in given_answers:
        formatted.append(data)
        if questions[i][1] != "input":
            formatted[i][1] = str(answers[i][(int(formatted[i][1]) - 1) * 2]).strip()
        if len(given_answers) > 9:
            if len(given_answers) > 99:
                formatted[i] = str(formatted[i][0][:14]) + ". Ditt svar var:  " + formatted[i][1]
            else:
                formatted[i] = str(formatted[i][0][:13]) + ". Ditt svar var:  " + formatted[i][1]
        else:
            formatted[i] = str(formatted[i][0][:12]) + ". Ditt svar var:  " + formatted[i][1]
        i += 1
    with open("svar.txt", "w", encoding="utf-8") as output:
        for line in formatted:
            output.writelines(line + '\n')

main()