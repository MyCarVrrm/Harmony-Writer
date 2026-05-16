import gurobipy as gp

m = gp.Model("harmony")
# data 1.0

meter = 4

duration = 8

BIGM = 1000

# Sets

B = range(meter*duration)

M = []
for i in range(duration):
    M += [[4*i + b for b in range(meter)]]

N = range(48)

P = range(4)
Parts = ["soprano", "Alto", "Tenor", "Bass"]

CReg = range(6)
C = [[12, 24, 16, 19, 28, 31, 36, 40, 43], [5, 17, 9, 12, 21, 24, 29, 33, 36, 41, 45], [7, 19, 11, 14, 23, 26, 31, 35, 38, 43, 47], [5, 14, 17, 21, 26, 29, 33, 38, 41, 45], [9, 21, 12, 16, 24, 28, 33, 36, 40, 45], [4, 7, 16, 19, 23, 28, 31, 35, 40, 43, 47], [14, 17, 21, 23, 26, 29, 33, 35, 38, 41, 45, 47], [7, 19, 24, 28, 31, 36, 40, 43], [7, 19, 11, 14, 23, 26, 29, 31, 35, 38, 41, 43, 47], [9, 12, 17, 21, 24, 27, 30, 33, 36, 39, 42, 45], [14, 18, 21, 24, 26, 30, 33, 36, 38, 42, 45], [4, 16, 20, 23, 28, 32, 35, 40, 44], [14, 18, 21, 26, 30, 33, 38, 42, 45]]
CBasslist = [2, 2, 2, 3, 2, 3, 1, 2, 2, 1, 1, 2, 2]
CBass = [[C[c][i] for i in range(CBasslist[c])] for c in range(len(C))]
ChordNames = ["Cmaj", "Fmaj", "Gmaj", "Dmin", "Amin", "Emin", "Bdim", "Gsus", "G7", "F#dim", "D7", "EMaj", "Dmaj"]
#               0        1       2       3      4       5       6         7    8      9       10     11      12
CList = range(len(C))
MajorScale = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 24, 26, 28, 29, 31, 33, 35, 36]

# Data

Ranges = [range(24, 45), range(17, 38), range(11, 31), range(4, 26)]

GivenMelody = [40, 40, 41, 43, 43, 41, 40, 38, 36, 36, 38, 40, 40, 40, 38, 38, 40, 40, 41, 43, 43, 41, 40, 38, 36, 36, 38, 40, 38, 38, 36, 36]
# GivenMelody = [40, 38, 36, 38, 40, 40, 40, 40, 38, 38, 38, 38, 40, 43, 43, 43, 40, 38, 36, 38, 40, 40, 40, 40, 38, 38, 40, 38, 40, 40, 40, 40]

GivenChords = [0,0,1,0,2,3,0,2,4,4,2,0,0,0,2,2,0,0,1,0,2,3,0,2,4,4,3,7,2,2,0,0]
FinalNotes = 2

BannedConsecutives = [0, 7, 12, 19, 24, 31, 36, 43]
FinalConsecutives = [0, 4, 5, 7, 12, 16, 19, 24]
GoodConsecutives = [3, 4, 8, 9, 15, 16, 20, 21, 27, 28, 32, 33]

# Variables

# Whether a note n is played on beat b by part p
X = {(b, n, p) : m.addVar(vtype=gp.GRB.BINARY) for b in B for n in N for p in P}

# For Banning Parallel is used on beat b
Pitch = {(b, p): m.addVar(vtype=gp.GRB.INTEGER) for b in B for p in P}
DefinePitch = {(b, p) : m.addConstr(Pitch[b, p] == gp.quicksum(n * X[b, n, p] for n in Ranges[p])) for b in B for p in P}

Diff = {(b, p1, p2) : m.addVar(vtype=gp.GRB.INTEGER) for b in B for p1 in range(3) for p2 in range(p1+1, 4)}
DefineDiff = {(b, p1, p2) : m.addConstr(Diff[b, p1, p2] == Pitch[b, p1] - Pitch[b, p2]) for b in B for p1 in range(3) for p2 in range(p1+1, 4)}

# Whether or not 2 parts are the interval k apart
DiffBool = {(b, p1, p2, k) : m.addVar(vtype=gp.GRB.BINARY) for b in B for p1 in range(3) for p2 in range(p1+1,4) for k in range(max(Ranges[p1])-min(Ranges[p2]))}
DefineDiffBool = {(b, p1, p2) : m.addConstr(gp.quicksum(k*DiffBool[b,p1,p2,k] for k in range(max(Ranges[p1]) - min(Ranges[p2]))) == Diff[b,p1,p2]) for b in B for p1 in range(3) for p2 in range(p1+1, 4)}
OnlyOneDiffBoolPerBeatPerSetsOfParts = {(b, p1, p2) : m.addConstr(gp.quicksum(DiffBool[b,p1,p2,k] for k in range(max(Ranges[p1])- min(Ranges[p2]))) == 1) for b in B for p1 in range(3) for p2 in range(p1+1, 4)}

# Whether the interval is positive or negative
W = {(b, p) : m.addVar(vtype=gp.GRB.BINARY) for b in B for p in P}
SetW = {(b, p) : 
    m.addConstr(Pitch[b+1, p] <= Pitch[b, p] + BIGM*W[b, p])
    for b in range(meter*duration-1) for p in P}
SetWAgain = {(b, p) :
    m.addConstr(Pitch[b+1, p] >= Pitch[b, p] + 1 - BIGM * (1-W[b, p]))
    for b in range(meter*duration-1) for p in P}

Change = {(b, p) : m.addVar(vtype=gp.GRB.INTEGER) for b in range(meter*duration-1) for p in P}
DefineChange = {(b, p) : m.addConstr(Change[b, p] >= Pitch[b+1, p] - Pitch[b, p]) for b in range(meter*duration - 1) for p in P}
DefinneChange = {(b, p) : m.addConstr(Change[b, p] >= Pitch[b, p] - Pitch[b+1, p]) for b in range(meter*duration - 1) for p in P}
DefinnneChange = {(b, p) : m.addConstr(Change[b, p] <= Pitch[b+1, p] - Pitch[b, p] + BIGM * (1-W[b, p])) for b in range(meter*duration - 1) for p in P}
DefinnnneChange = {(b, p) : m.addConstr(Change[b, p] <= Pitch[b, p] - Pitch[b+1, p] + BIGM * W[b, p]) for b in range(meter*duration - 1) for p in P}

BassRoot = {b : m.addVar(vtype=gp.GRB.BINARY) for b in B}

# Constraints

EachBeatNeedsANote = {(b, p) :
    m.addConstr(gp.quicksum(X[b, n, p] for n in N) == 1)
    for b in B for p in P}
    
GivenMelodyObserved = {b :
    m.addConstr(X[b, GivenMelody[b], 0] ==  1)
    for b in B}
    
ChordalNotes = {(b, p) :
    m.addConstr(gp.quicksum(X[b, n, p] for n in C[GivenChords[b]]) == 1)
    for b in B for p in P}
    
NoOverLappingParts = {(b, p) :
    m.addConstr(gp.quicksum(n * X[b, n, p] for n in N) >= gp.quicksum(n * X[b, n, p+1] for n in N))
    for b in B for p in range(3)}

NoCrossingParts = {(b, p) :
    m.addConstr(gp.quicksum(n * X[b, n, p] for n in N) >= gp.quicksum(n * X[b+1, n, p+1] for n in N))
    for b in range(meter*duration -1) for p in range(3)}
    
PartsWithinOctaves = {(b, p) :
    m.addConstr(gp.quicksum(n*X[b, n, p] for n in N) - gp.quicksum(n * X[b, n, p+1] for n in N) <= 12)
    for b in B for p in range(2)}
    
PartsMustBeInRange = {(b, p) :
    m.addConstr(gp.quicksum(X[b, n, p] for n in Ranges[p]) == 1)
    for b in B for p in P}

AltoTenorNoJumpsDown = {(b, p) :
    m.addConstr(gp.quicksum(n*X[b,n,p] for n in N) - gp.quicksum(n*X[b+1,n,p] for n in N) <= 7)
    for b in range(meter*duration -1) for p in range(1,3)}
    
AltoTenorNoJumpsUp = {(b, p) :
    m.addConstr(gp.quicksum(n*X[b,n,p] for n in N) - gp.quicksum(n*X[b+1,n,p] for n in N) >= -7)
    for b in range(meter*duration -1) for p in range(1,3)}

BassNoJumpsDown = {b :
    m.addConstr(gp.quicksum(n*X[b,n,3] for n in N) - gp.quicksum(n*X[b+1,n,3] for n in N) <= 12)
    for b in range(meter*duration -1)}
    
BassNoJumpsUp = {b :
    m.addConstr(gp.quicksum(n*X[b,n,3] for n in N) - gp.quicksum(n*X[b+1,n,3] for n in N) >= -12)
    for b in range(meter*duration -1)}   

SetBassRoot = {b :
    m.addConstr(BassRoot[b] == gp.quicksum(X[b,n,3] for n in CBass[GivenChords[b]]))
    for b in B}
    

m.setObjective(gp.quicksum(Change[b, p] for b in range(meter*duration-1) for p in range(1,4)) - 3*gp.quicksum(DiffBool[b, p1, p2, k] for (b,p1,p2,k) in DiffBool if k in GoodConsecutives) - 15*gp.quicksum(BassRoot[b] for b in B),gp.GRB.MINIMIZE)

#Lazy Benders setup
while True:
    Cuts = 0
    m.optimize()
    
    #Get Solution
    Solution = {}
    for p in P:
        for b in B:
            for n in N:
                if X[b,n,p].x >= 0.5:
                    Solution[b,p] = n
    
    
    #Add our Benders Cuts
    for p1 in range(3):
        for p2 in range(p1+1, 4):
            for b in range(meter*duration-1):
                #Ignore if one part is not moving
                if not Solution[b,p1]==Solution[b+1,p1] and not Solution[b,p2]==Solution[b+1,p2]:
                    if Solution[b,p1] - Solution[b, p2] in BannedConsecutives and Solution[b+1,p1] - Solution[b+1,p2] in BannedConsecutives:
                        #Removes bad parallel intervals
                        if Solution[b,p1] - Solution[b, p2] == Solution[b+1,p1] - Solution[b+1,p2]:
                            m.addConstr(X[b,Solution[b,p1],p1]+X[b,Solution[b,p2],p2]+X[b+1,Solution[b+1,p1],p1]+X[b+1,Solution[b+1,p2],p2] <= 3)
                            Cuts += 1
                        else:
                            # Removes the sneaky consecutives bad intervals
                            if (Solution[b,p1] - Solution[b, p2]) % 12 == (Solution[b+1,p1] - Solution[b+1,p2]) % 12:
                                m.addConstr(X[b,Solution[b,p1],p1]+X[b,Solution[b,p2],p2]+X[b+1,Solution[b+1,p1],p1]+X[b+1,Solution[b+1,p2],p2] <= 3)
                                Cuts += 1
                                
                    
    
    if Cuts == 0:
        break
    print("****************************")
    print(Cuts)


# Print
for p in P:
    print("Part", Parts[p])
    for ms in M:
        print([sum(j * X[i, j, p].x for j in N) for i in ms], "|")
    print("********************")