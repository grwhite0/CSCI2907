# Washington and Lee University Panhellenic Council Formal Recruitment S&P Round Scheduler
# Lela Ganske and Gaby White

import pulp as plp
import itertools
import csv

# Input should be a csv of information on potential new members where the first column is a unique Council ID
# We should change this to whatever you're actually going to upload to it, just a list of names with IDs?

source = open("C:/Users/gabri/Downloads/PNM_Schedules_Edited.csv", 'r', newline = "")
file = csv.reader(source)
next(file)

num_pnms = sum(1 for row in file)
target = 45

council_ids = [line.pop(0) for line in file]
parties = [i for i in range(1,5)]

matches = []

for i in range(len(council_ids)):
    matches += itertools.product([council_ids[i]],file[i])

prob = plp.LpProblem("Sisterhood_Scheduler", plp.LpMinimize)

vars = plp.LpVariable.dicts("x", (matches, parties), cat=plp.LpBinary)
    
# PNM does not visit any house more than once
for pnm, house in matches:                                                  # For every match
    one_house_all_parties = [vars[(pnm,house),party] for party in parties] # A list of variables of that match at every round
    prob.addConstraint(plp.lpSum(one_house_all_parties) == 1)               # The sum of that list equals 1

# PNM does not visit more than one house at a time
for pnm in council_ids :
    for party in parties :
        all_houses_one_party = []
        for key in vars:
            if key[0][0] == pnm and key[1] == party:
                all_houses_one_party.append(vars[key])
        prob.addConstraint(plp.lpSum(all_houses_one_party) == 1)

chapters = ["Alpha Delta Pi", "Chi Omega", "Delta Society", "Kappa Alpha Theta", "Kappa Kappa Gamma", "Pi Beta Phi"]

count = {}
for house in chapters:
    for party in parties:
        count[house, party] = plp.lpSum(
            var for ((pnm,h),p), var in vars.items() if h == house and p == party
        )
        
high = plp.LpVariable.dicts("high", chapters, lowBound = 0, cat=plp.LpInteger)
low = plp.LpVariable.dicts("low", chapters, lowBound = 0, cat=plp.LpInteger)

for house in chapters:
    for party in parties:
        prob.addConstraint(high[house] >= count[house, party])
        prob.addConstraint(low[house] <= count[house, party])

prob.setObjective(plp.lpSum(high[house] - low[house] for house in chapters))

prob.solve()

schedule = {pnm: [None]*4 for pnm in council_ids}

for (pnm, house), party in vars:
    if vars[(pnm, house), party].varValue > 0.5:
        schedule[pnm][party-1] = house

with open("Scheduled_SP_1.0.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Council ID"] + [f"Party {i}" for i in parties])
    for pnm in council_ids:
        writer.writerow([pnm] + schedule[pnm])

source.close()
