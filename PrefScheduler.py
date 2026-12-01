# Washington and Lee University Panhellenic Council Formal Recruitment Preference Round Scheduler
# Lela Ganske and Gaby White

import pulp as plp
import itertools
import csv
import math

source = open("Synthetic_Pref_Data.csv", 'r', newline = "")
file = list(csv.reader(source))
file.pop(0)

num_pnms = sum(1 for row in file)

council_ids = [line.pop(0) for line in file]

parties = [i for i in range(1,3)]

matches = []

for i in range(len(council_ids)):
    match_row = file[i]
    matches += itertools.product(council_ids[i],match_row)

prob = plp.LpProblem("Pref_Scheduler", plp.LpMinimize)

vars = prob.add_variable_dict("x", (matches, parties), cat=plp.LpBinary)
    
# PNM does not visit any house more than once
for pnm, house in matches:                                                  # For every match
    one_house_all_parties = [vars[(pnm,house),party] for party in parties] # A list of variables of that match at every round
    prob.addConstraint(plp.lpSum(one_house_all_parties) == 1)               # The sum of that list equals 1

'''
# PNM does not visit more than one house at a time
for pnm in council_ids :
    for party in parties :
        all_houses_one_party = [vars[(pnm,house),party] for house in houses]
        prob.addConstraint(plp.lpSum(all_houses_one_party) == 1)

# PNM is not scheduled for a house they're not invited back to

m = plp.LpVariable("Max_Deviation", lowBound = 0)

for house in houses:
    for party in parties:
        all_pnms_one_house_one_party = plp.lpSum(vars[(pnm, house), party] for pnm in council_ids)
        prob.addConstraint(m >= all_pnms_one_house_one_party - target)
        prob.addConstraint(m >= target - all_pnms_one_house_one_party)

prob.setObjective(m)
'''
prob.solve()

schedule = {pnm: [None]*2 for pnm in council_ids}

for (pnm, house), party in vars:
    if vars[(pnm, house), party].varValue > 0.5:
        schedule[pnm][party] = house

with open("Scheduled_Pref_1.0.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Council ID"] + [f"Party {i}" for i in parties])
    for pnm in council_ids:
        writer.writerow([pnm] + schedule[pnm])

source.close()

print(plp.LpStatus[prob.status])
