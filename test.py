mydict = {
    "bob" : [(2, 0)]
}

if "bob" in mydict:
    mydict["bob"].append((1, 2))


print(mydict)