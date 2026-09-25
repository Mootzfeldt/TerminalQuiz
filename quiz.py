import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

questions = np.loadtxt("questions.txt", dtype = 'str', delimiter = "|", usecols = (0))
answers = np.loadtxt("answers.txt", dtype = 'str', delimiter = "|", usecols = (0, 1, 2, 3, 4, 5, 6, 7))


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

def init_questions_engine():
    quiz_completed = False
    current_question = 0
    while not quiz_completed:
        print(questions[current_question])
        for j in range(len(answers[current_question]) // 2):
            print(f"  ({j+1}) ", end='')
            print(answers[current_question][j * 2], end='')
        print("")
        svar = input("Velg svar alternativ:")
        try:
            svar = int(svar)
        except:
            print("Skriv et av svar alternativene.")
            continue
        if svar >= 1 and svar <= 4:
            correct_answer = 0
            for k in range(len(answers[current_question]) // 2):
                if int(answers[current_question][k*2 + 1]) == 1:
                     print("Fant svar")
                     correct_answer = k + 1
            if svar == correct_answer:
                print("Riktig svar!")
                current_question += 1
                continue
        if len(questions) == current_question:
                quiz_completed = True


def main():
    intro()
    #show_image("penger.png")
    init_questions_engine()

main()
