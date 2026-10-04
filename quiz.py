import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

questions = np.loadtxt("questions.txt", dtype = 'str', delimiter = "|", usecols = (0, 1, 2))
answers = np.loadtxt("answers.txt", dtype = 'str', delimiter = "|", usecols = (0, 1, 2, 3, 4, 5, 6, 7))
graph_metadata = np.loadtxt("graph_metadata.txt", dtype = 'str', delimiter = "|", usecols = (0, 1, 2, 3))


def intro():
    ''' Spør om navn til brukeren og gir en velkomst.
    Skrevet av meg selv.'''
    while (True):
        username = str(input("Hva heter du? "))
        username_allowed = True
        for character in username:
            if not character.isalpha():
                username_allowed = False
        if not (len(username) < 3 or len(username) > 12) and username_allowed:
            break
        print('Navnet er for ulovlig. Må være mellom 3 og 12 tegn og kun bokstaver.')

    print('Hei,', username)

def show_image(filnavn):
    ''' Initialiserer matplot image.
    Skrevet av meg selv.'''
    img = Image.open(filnavn)
    img.show()

def f1(x):
    ''' Funksjonen til grafen til spørsmål 3.
    Skrevet av meg selv.'''
    return -0.2 * x + 6

def plot_graf(x, y, xlabel, ylabel, title, windowtitle):
    ''' Plotter en graf med x verdier, y verdier, 
    xlabel for tekst vedsiden av x aksen, ylabel for tekst vedsiden av y aksen, 
     title for tekst over grafen og windowtitle for tekst i tittelen til vinduet. '''
    fig, ax = plt.subplots()
    fig.canvas.manager.set_window_title(windowtitle)
    ax.grid(True)
    ax.plot(x, y)
    ax.set(xlabel=xlabel, ylabel=ylabel, title=title)
    plt.show()

def init_questions_engine():
    ''' Starter spørsmålstillings løkken.'''
    quiz_completed = False
    current_question = 0
    while not quiz_completed:
        if questions[current_question][1] == "multiple_choice":
            while not multiple_choice_question(current_question):
                print("Feil svar")
            current_question += 1
        if len(questions) == current_question:
                print("finish")
                quiz_completed = True

def multiple_choice_question(question_number):
    print(questions[question_number])
    # Vis bilde hvis et bilde er gitt
    if questions[question_number][2] != "":
        show_image(questions[question_number][2])
    # Vis graf hvis eksisterer
    if graph_metadata[question_number][0] != "":
        plot_graf(np.arange(0,30,0.1), f1(np.arange(0,30,0.1)), graph_metadata[question_number][1], graph_metadata[question_number][2])
    for j in range(len(answers[question_number]) // 2):
        print(f"  ({j+1}) ", end='')
        print(answers[question_number][j * 2], end='')
    print("")
    svar = input("Velg svar alternativ:")
    try:
        svar = int(svar)
    except:
        print("Skriv et av svar alternativene.")
        return False
    if svar >= 1 and svar <= 4:
        correct_answer = 0
        for k in range(len(answers[question_number]) // 2):
            if int(answers[question_number][k*2 + 1]) == 1:
                    correct_answer = k + 1
        if svar == correct_answer:
            return True
        else:
            return False


def main():
    intro()
    init_questions_engine()

main()
