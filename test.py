import numpy as np

spørsmål = np.loadtxt("spørsmål.txt", delimiter="|", encoding="utf-8", dtype = "str")

elevens_svar = []
for i in range(len(spørsmål)):
    elevens_svar.append([f"Spørsmål {i + 1}"])

for i in range(len(spørsmål)):
    print(spørsmål[i][0])
    svar = input("Hva er ditt svar? ")
    elevens_svar[i].append(svar)

np.savetxt("dinesvar.txt", elevens_svar, fmt="%s", encoding="utf-8")