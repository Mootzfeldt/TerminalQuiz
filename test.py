def sekv_i_tabell(sekv, tab, sammen = True):
    svar = []
    for j in range(len(tab[0])):
        ct = 0
        for i in range(len(tab)):
            if tab[i][j] == sekv[ct]:
                ct += 1
                if ct == len(sekv):
                    svar.append((i,j))
                    ct = 0
            elif sammen:
                ct = 0
    return svar

liste = [
    [ 0,   1,  2,  3, "A", "B"], 
    ["C",  4,  5, "D", 6,  "E"], 
    ["F", "G", 0,  1,  2,  "H"]
]

print(sekv_i_tabell([2, 0], liste, False))